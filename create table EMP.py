import mysql.connector as c
con=c.connect(host="localhost",user="root",passwd="root",database="payroll")
cursor=con.cursor()
query="CREATE TABLE EMP(ECODE INT(6) PRIMARY KEY, FNAME VARCHAR(20) NOT NULL, LNAME VARCHAR(20) NOT NULL, DESIG CHAR(15) NOT NULL, LEVEL INT(2) NOT NULL, GENDER CHAR DEFAULT 'M', DOB DATE, DOJ DATE, MOB VARCHAR(11), PAN CHAR(10), ACNO VARCHAR(15), IFSC CHAR(11),BASIC INT(6), TA INT(4), HRAYN CHAR,NPSYN CHAR)"
cursor.execute(query)
con.commit()
