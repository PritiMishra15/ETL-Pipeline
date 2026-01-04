import pyodbc

def get_connection():
    return pyodbc.connect(
        'Driver={SQL Server};'
                      'Server=PR1T1-M\SQLEXPRESS;'
                      'Database=BOD;'
               
                      'Trusted_Connection=yes;')

    