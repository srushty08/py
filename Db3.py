import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Shubham@1978",
    database=" d.py"
)

print("DB3 Connected!")

cursor = conn.cursor()
"""
cursor.execute("CREATE TABLE files (
    id INT AUTO_INCREMENT PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,
    file_data LONGBLOB)")

print("Table Created Successfully!")
"""
# Read binary data
file=open("files","rb")
data=file.read()
print(data)
file.close()

query = "INSERT INTO files (file_name, file_data) VALUES (%s, %s)"
values=(r"D:\Pictures\1714547690333.jpg","data")
cursor.execute(query,values)
conn.commit()
print("Data Save")
cursor.close()
conn.close()

"""
# fetch
cursor.execute("select * from files where id=%s",(1,))
record=cursor.fetchone()
if record:
    filename=record[1]
    filedata=record[2]
    # save to sys
    file=open(filename,"wb")
    file.write(filedata)
    file.close()
    print("downl....")
else:
    print("record not found")

cursor.close()
conn.close()
"""