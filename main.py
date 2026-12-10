from flask import Flask, request, render_template,redirect,flash,url_for
import mysql.connector as c

app = Flask(__name__)
app.secret_key = '12221'


con=c.connect(host="localhost",user="root",passwd="root",database="payroll")

# Create cursor
cursor = con.cursor()

@app.route('/')
def login():
    return render_template('login.html')
@app.route('/register')
def register():
    return render_template('registration.html')

@app.route('/home')
def home():
    return render_template('home.html')

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        ecode = request.form['ecode']
        fname = request.form['fname']
        lname = request.form['lname']
        designation = request.form['designation']
        gender = request.form['gender']
        dob = request.form['dob']
        doj = request.form['doj']
        mobile = request.form['mobile']
        pan = request.form['pan']
        bank_account = request.form['bank_account']
        ifsc = request.form['ifsc']
        pay_level = request.form['pay_level']
        basic_salary = request.form['basic_salary']
        transport_allowance = request.form['transport_allowance']
        hra = request.form['hra']
        nps = request.form['nps']

        # Insert data into MySQL table
        query="insert into EMP values({},'{}','{}','{}',{},'{}','{}','{}','{}','{}','{}','{}',{},{},'{}','{}')".format(ecode,fname,lname,designation,pay_level,gender,dob,doj,mobile,pan,bank_account,ifsc,basic_salary,transport_allowance,hra,nps)
        cursor.execute(query)
        con.commit()

        return 'Data submitted successfully!'
    return render_template('index.html')


@app.route('/display_employees')
def display_employees():
    cursor.execute("SELECT * FROM EMP")
    employees = cursor.fetchall()
    return render_template('display_employees.html', employees=employees)

@app.route('/remove_employee', methods=['GET', 'POST'])
def remove_employee():
    if request.method == 'POST':
        ecode = request.form['ecode']
        query="select * from EMP where ECODE={}".format(ecode)
        cursor.execute(query)
        emp = cursor.fetchone()
        if emp:
            query = "DELETE FROM EMP WHERE ECODE={}".format(ecode)
            cursor.execute(query)
            con.commit()
            flash(f"Employee with ECODE {ecode} removed successfully!", "success")
        else:
            flash("Employee not found!", "danger")
        return redirect(url_for('remove_employee'))
        
    return render_template('remove_employee.html')


@app.route('/promote_employee', methods=['GET', 'POST'])
def promote_employee():
    if request.method == 'POST':
        ecode = request.form['ecode']
        salary_increment = int(request.form['salary_increment'])
        new_designation = request.form['new_designation']
        
        query = f"SELECT * FROM EMP WHERE ECODE={ecode}"
        cursor.execute(query)
        emp = cursor.fetchone()
        if emp:
            new_salary = emp[12] + salary_increment
            query = f"UPDATE EMP SET BASIC={new_salary}, DESIG='{new_designation}' WHERE ECODE={ecode}"
            cursor.execute(query)
            con.commit()
            flash(f"Employee {ecode} promoted with new salary {new_salary} and designation {new_designation}!", "success")
        else:
            flash("Employee not found!", "danger")
        return redirect(url_for('promote_employee'))
    return render_template('promote_employee.html')

@app.route('/search_employee', methods=['GET', 'POST'])
def search_employee():
    result = None
    if request.method == 'POST':
        search_type = request.form['search_type']
        search_value = request.form['search_value']
        
        if search_type == 'ecode':
            query = f"SELECT * FROM EMP WHERE ECODE={search_value}"
        elif search_type == 'ename':
            query = f"SELECT * FROM EMP WHERE FNAME LIKE '%{search_value}%'"
        else:
            flash("Invalid search type selected!", "danger")
            return redirect(url_for('search_employee'))
        
        cursor.execute(query)
        result = cursor.fetchall()
        if not result:
            flash("No employee found matching the criteria!", "warning")
    
    return render_template('search_employee.html', result=result)



@app.route('/set_da_hra', methods=['GET', 'POST'])
def set_da_hra():
    if request.method == 'POST':
        da = request.form['da']
        hra = request.form['hra']
        
        # Insert DA and HRA rates into the SETTER table
        query = f"INSERT INTO SETTER VALUES ({da}, {hra})"
        cursor.execute(query)
        con.commit()
        return "DA and HRA rates updated successfully!"
    return render_template('set_da_hra.html')


@app.route('/current_da_hra')
def current_da_hra():
    # Fetch the latest DA and HRA rates
    query = "SELECT * FROM SETTER"
    cursor.execute(query)
    rates = cursor.fetchall()
    if rates:
        da, hra = rates[-1][0], rates[-1][1]  # Latest values
    else:
        da, hra = "Not Set", "Not Set"
    return render_template('current_da_hra.html', da=da, hra=hra)


def get_current_da_hra():
    # Fetch the latest DA and HRA rates
    query = "SELECT * FROM SETTER"
    cursor.execute(query)
    rates = cursor.fetchall()
    if rates:
        da, hra = rates[-1][0], rates[-1][1]  # Latest values
        return da,hra
    else:
        da, hra = "0", "0"
    return render_template('current_da_hra.html')

@app.route('/salary_entry', methods=['GET', 'POST'])
def salary_entry():
    if request.method == 'POST':
        year = request.form['year']
        month = request.form['month']
        ecode = request.form['ecode']
        days_worked = int(request.form['days_worked'])
        other_allowance = int(request.form['other_allowance'])
        deductions = int(request.form['deductions'])
        income_tax = int(request.form['income_tax'])
        lfee=int(request.form['lfee'])
        
        # Fetch employee details
        query = f"SELECT * FROM EMP WHERE ECODE={ecode}"
        cursor.execute(query)
        emp = cursor.fetchone()
        
        if not emp:
            flash("Employee not found!", "danger")
            return redirect(url_for('salary_entry'))

        basic_salary = emp[12]
        da_percent,hra_percent = get_current_da_hra()
        da = basic_salary * da_percent / 100
        data = emp[13] * da_percent/100
        hra = basic_salary * hra_percent / 100
        nps_m= (basic_salary + da)*10/100
        gross_salary  = basic_salary + da + data + hra + nps_m + other_allowance
        nps_o=nps_m
        gpf=basic_salary *6/100

        total_deductions = deductions + income_tax + nps_m + nps_o + gpf + lfee
        net_salary = gross_salary - total_deductions

        # Insert salary details into PAY table
        query2="insert into PAY values({},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{})".format(year,month,ecode,days_worked,da,data,hra,nps_m,other_allowance,gross_salary,income_tax,nps_o,gpf,lfee,deductions,total_deductions,net_salary)
        # query = f"""
        # INSERT INTO PAY (YEAR, MONTH, ECODE, NODAYS, DA, HRA, OTHER_ALLOWANCE, DEDUCTIONS, INCOME_TAX, GROSS, NET_SALARY)
        # VALUES ({year}, {month}, {ecode}, {days_worked}, {da}, {hra}, {other_allowance}, {deductions}, {income_tax}, {gross_salary}, {net_salary})
        # """
        cursor.execute(query2)
        con.commit()
        flash("Salary entry successfully saved!", "success")
        return redirect(url_for('show_paybill'))

    return render_template('salary_entry.html')

@app.route('/show_paybill')
def show_paybill():
    query = "SELECT * FROM PAY"
    cursor.execute(query)
    paybill = cursor.fetchall()
    return render_template('show_paybill.html', paybill=paybill)

if __name__ == '__main__':
    app.run(debug=True)