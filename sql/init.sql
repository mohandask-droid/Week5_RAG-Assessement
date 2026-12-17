-- Task 3: HR database + read-only user
DROP TABLE IF EXISTS leave_balances, employees;
CREATE TABLE employees (emp_id TEXT PRIMARY KEY, name TEXT, department TEXT);
CREATE TABLE leave_balances (emp_id TEXT PRIMARY KEY REFERENCES employees, annual_left INT, sick_left INT);
INSERT INTO employees VALUES
 ('E001','Arun','Engineering'),('E002','Priya','Engineering'),('E003','Karthik','HR'),('E004','Divya','Finance'),
 ('E005','Ravi','Sales'),('E006','Meena','Engineering'),('E007','Suresh','Sales'),('E008','Anitha','Finance');
INSERT INTO leave_balances VALUES
 ('E001',12,8),('E002',5,10),('E003',14,12),('E004',9,6),('E005',3,11),('E006',16,9),('E007',7,7),('E008',11,12);

DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'rag_reader') THEN
    CREATE ROLE rag_reader LOGIN PASSWORD 'reader_pass';   -- local demo password only
  END IF;
END $$;
GRANT USAGE ON SCHEMA public TO rag_reader;
GRANT SELECT ON employees, leave_balances TO rag_reader;
ALTER ROLE rag_reader SET default_transaction_read_only = on;
