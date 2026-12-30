---

## Project 3: Employee Attrition Analysis (SQL, Power BI)
Target folder: `03_employee_attrition_analysis/`

### `09_attrition_schema_and_queries.sql`
```sql
CREATE TABLE employees (
    employee_id INT PRIMARY KEY,
    department VARCHAR(50) NOT NULL,
    role VARCHAR(80) NOT NULL,
    hire_date DATE NOT NULL,
    termination_date DATE NULL,
    attrition_flag INT NOT NULL CHECK (attrition_flag IN (0, 1)),
    monthly_salary DECIMAL(10, 2) NOT NULL
);

INSERT INTO employees VALUES
    (1, 'Sales', 'Account Executive', '2023-01-10', '2025-04-15', 1, 52000),
    (2, 'Sales', 'SDR', '2024-02-01', '2025-08-20', 1, 38000),
    (3, 'Sales', 'Sales Manager', '2021-06-01', NULL, 0, 90000),
    (4, 'Engineering', 'Data Engineer', '2022-03-15', NULL, 0, 110000),
    (5, 'Engineering', 'QA Analyst', '2023-07-01', '2025-02-10', 1, 65000),
    (6, 'HR', 'Recruiter', '2023-05-10', NULL, 0, 55000),
    (7, 'Operations', 'Analyst', '2022-09-01', '2025-06-30', 1, 48000),
    (8, 'Operations', 'Coordinator', '2024-01-15', '2025-09-12', 1, 42000);

SELECT
    department,
    COUNT(*) AS total_headcount,
    SUM(attrition_flag) AS employees_left,
    ROUND(100.0 * SUM(attrition_flag) / COUNT(*), 2) AS attrition_rate_pct,
    ROUND(AVG(monthly_salary), 2) AS avg_monthly_salary
FROM employees
GROUP BY department
ORDER BY employees_left DESC, attrition_rate_pct DESC;
