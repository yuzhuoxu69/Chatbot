"""Validate the built database against the original XPT files."""
import shutil

import duckdb
import pandas as pd
import pyreadstat
import pytest

from src import build_database as builder


@pytest.fixture(scope="module")
def db():
    with duckdb.connect(str(builder.DB), read_only=True) as con:
        yield con


@pytest.mark.parametrize("file", builder.SOURCES)
def test_source(db, file):
    name, rows, width = builder.SOURCES[file]
    data = db.execute(f"SELECT * FROM {name} ORDER BY SEQN").df()
    original = pyreadstat.read_xport(builder.ROOT / "data/raw" / f"{file}.xpt")[0]
    assert data.shape == (rows, width)
    assert data.SEQN.is_unique and data.SEQN.notna().all()
    assert db.execute(f"DESCRIBE {name}").fetchone()[:4] == ("SEQN", "BIGINT", "NO", "PRI")
    original["SEQN"] = original.SEQN.astype("int64")
    pd.testing.assert_frame_equal(data, original.sort_values("SEQN").reset_index(drop=True), check_exact=True)


@pytest.mark.parametrize("name,n,width", [("participant_master", 9254, 19), ("adult_analysis", 5569, 25)])
def test_cardinality(db, name, n, width):
    assert db.execute(f"SELECT count(*), count(DISTINCT participant_id) FROM {name}").fetchone() == (n, n)
    assert len(db.execute(f"DESCRIBE {name}").fetchall()) == width


def test_mapping_and_design(db):
    master = db.execute("SELECT * FROM participant_master ORDER BY participant_id").df().set_index("participant_id")
    for name, _, _ in builder.SOURCES.values():
        source = db.execute(f"SELECT * FROM {name} ORDER BY SEQN").df().set_index("SEQN")
        for old, new in builder.FIELDS.items():
            if old in source:
                pd.testing.assert_series_equal(master[new], source[old].reindex(master.index),
                                               check_names=False, check_exact=True)
        for flag, component in builder.FLAGS.items():
            if name == component:
                assert (master[flag] == master.index.isin(source.index)).all()
    assert (master.exam_weight == 0).sum() == 550
    adults = db.execute("SELECT * FROM adult_analysis ORDER BY participant_id").df().set_index("participant_id")
    pd.testing.assert_frame_equal(adults[master.columns], master[master.age >= 20], check_exact=True)


@pytest.mark.parametrize("condition", [
    "bmi IS NULL AND (bmi_category IS NOT NULL OR obesity IS NOT NULL)",
    "obesity IS DISTINCT FROM CAST(bmi >= 30 AS INTEGER)",
    "hba1c IS NULL AND hba1c_category IS NOT NULL",
    "diagnosed_diabetes IS DISTINCT FROM (CASE WHEN diabetes_status IN (1,2) THEN 2-diabetes_status END)",
    "known_pregnancy IS DISTINCT FROM (CASE WHEN pregnancy_status IN (1,2) THEN 2-pregnancy_status END)",
    "age_group IS DISTINCT FROM (CASE WHEN age >= 60 THEN '60+' WHEN age >= 40 THEN '40–59' ELSE '20–39' END)",
])
def test_derivations(db, condition):
    assert db.execute(f"SELECT count(*) FROM adult_analysis WHERE {condition}").fetchone()[0] == 0


@pytest.mark.parametrize("field,thresholds,labels", [
    ("bmi", [18.49, 18.5, 24.99, 25, 29.99, 30, None],
     ["Underweight", "Normal weight", "Normal weight", "Overweight", "Overweight", "Obesity", None]),
    ("hba1c", [5.69, 5.7, 6.49, 6.5, None],
     ["Normal range", "Prediabetes range", "Prediabetes range", "Diabetes range", None]),
])
def test_boundaries(db, field, thresholds, labels):
    for value, expected in zip(thresholds, labels, strict=True):
        assert db.execute(f"SELECT classify_{field}(?::DOUBLE)", [value]).fetchone()[0] == expected


def test_queries(db):
    queries = builder.queries()
    assert len(queries) >= 10
    for query in queries:
        result = db.execute(query).df()
        assert len(result) and result.basis.eq("unweighted").all()
        if "proportion" in result:
            assert (result.valid_n == result.denominator).all()
            assert (result.valid_n + result.excluded_n).sum() == (4517 if "WHERE diabetes_status = 2" in query else 5569)
            assert ((result.numerator / result.denominator - result.proportion).abs() <= 0.0000051).all()


def test_failed_rebuild_rolls_back(tmp_path, monkeypatch):
    copy = tmp_path / "copy.duckdb"
    shutil.copyfile(builder.DB, copy)
    monkeypatch.setattr(builder, "SQL", tmp_path)
    (tmp_path / "create_views.sql").write_text("SELECT * FROM missing_relation")
    with duckdb.connect(str(copy)) as con:
        con.execute("ALTER TABLE demographics ADD COLUMN rollback_marker BOOLEAN")
        with pytest.raises(duckdb.CatalogException):
            builder.build(con)
        assert con.execute("SELECT count(*) FROM adult_analysis").fetchone()[0] == 5569
        assert con.execute("SELECT count(rollback_marker) FROM demographics").fetchone()[0] == 0
