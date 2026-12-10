import mysql.connector as c
con=c.connect(host="localhost",user="root",passwd="root",database="payroll")
cursor=con.cursor()
query="CREATE TABLE PAY(YEAR INT(4), MONTH INT(2), ECODE INT(6), NODAYS INT(2) NOT NULL, DA INT(6), DATA INT(5), HRA INT(5), NPS_M INT(5), OTHER_ALLW INT(5), GROSS INT(6), ITAX INT(6), NPS_O INT(5), GPF INT(5) DEFAULT 0, LCFEE INT(5), ODEDUCT INT(5), TOT_DEDUC INT(7), NETSAL INT(7), PRIMARY KEY(ECODE), FOREIGN KEY (ECODE) REFERENCES EMP(ECODE) on delete cascade on update cascade)"
cursor.execute(query)
con.commit()
