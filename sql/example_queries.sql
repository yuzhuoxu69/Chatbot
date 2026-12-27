-- 1. Total participants
SELECT 'unweighted' AS basis, count(*) AS participants FROM participant_master;

-- 2. Adults aged 20+
SELECT 'unweighted' AS basis, count(*) AS adults FROM adult_analysis;

-- 3. Adult age group and sex distribution
SELECT 'unweighted' AS basis, age_group, sex, count(*) AS participants
FROM adult_analysis GROUP BY age_group, sex ORDER BY age_group, sex;

-- 4. Mean adult BMI by sex
SELECT 'unweighted' AS basis, sex, count(bmi) AS valid_n,
       count(*) - count(bmi) AS excluded_n, round(avg(bmi), 3) AS mean_bmi
FROM adult_analysis GROUP BY sex ORDER BY sex;

-- 5. Adult BMI distribution including missing values
SELECT 'unweighted' AS basis, bmi_category, count(*) AS participants
FROM adult_analysis GROUP BY bmi_category ORDER BY bmi_category;

-- 6. Self-reported diabetes among adults with a yes or no response
SELECT 'unweighted' AS basis, age_group, sum(diagnosed_diabetes) AS numerator,
       count(diagnosed_diabetes) AS denominator, count(diagnosed_diabetes) AS valid_n,
       count(*) - count(diagnosed_diabetes) AS excluded_n,
       round(numerator / nullif(denominator, 0), 5) AS proportion
FROM adult_analysis GROUP BY age_group ORDER BY age_group;

-- 7. Mean adult HbA1c (%) by original DIQ010 code
SELECT 'unweighted' AS basis, diabetes_status, count(hba1c) AS valid_n,
       count(*) - count(hba1c) AS excluded_n, round(avg(hba1c), 3) AS mean_hba1c
FROM adult_analysis GROUP BY diabetes_status ORDER BY diabetes_status;

-- 8. Obesity among adults with BMI, regardless of pregnancy status
SELECT 'unweighted' AS basis, age_group, sum(obesity) AS numerator,
       count(obesity) AS denominator, count(obesity) AS valid_n,
       count(*) - count(obesity) AS excluded_n,
       round(numerator / nullif(denominator, 0), 5) AS proportion
FROM adult_analysis GROUP BY age_group ORDER BY age_group;

-- 9. Self-reported diabetes by BMI category. NULL is a separate missing-BMI group.
SELECT 'unweighted' AS basis, bmi_category, sum(diagnosed_diabetes) AS numerator,
       count(diagnosed_diabetes) AS denominator, count(diagnosed_diabetes) AS valid_n,
       count(*) - count(diagnosed_diabetes) AS excluded_n,
       round(numerator / nullif(denominator, 0), 5) AS proportion
FROM adult_analysis GROUP BY bmi_category ORDER BY bmi_category;

-- 10. Higher laboratory readings among adults reporting no diabetes
SELECT 'unweighted' AS basis, count(*) FILTER (WHERE hba1c >= 6.5) AS numerator,
       count(hba1c) AS denominator, count(hba1c) AS valid_n,
       count(*) - count(hba1c) AS excluded_n,
       round(numerator / nullif(denominator, 0), 5) AS proportion
FROM adult_analysis WHERE diabetes_status = 2;
