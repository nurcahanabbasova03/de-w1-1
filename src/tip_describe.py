import duckdb
print(duckdb.sql("DESCRIBE SELECT * FROM 'sales_1.csv'"))