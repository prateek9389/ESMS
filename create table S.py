import mysql.connector as c
con=c.connect(host="localhost",user="root",passwd="root",database="payroll")
cursor=con.cursor()
query="CREATE TABLE SETTER(DAP INT(3), HRAP INT(2))"
cursor.execute(query)
con.commit()
