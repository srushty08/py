#class & obj

class emp: #parent class
    def __init__ (self):
        print("Emp_data")


    def Emp_data(self, name, age ):
        self.name=name
        self.age=age
        print(f"Emp name is: {self.name} Emp Age is : {self.age}")

class emp_Job(emp): #child Class
    def __init__(self):
        pass

    def Emp_Expence(self, sal , room_rent):
        self.sal=sal
        self.room_rent=room_rent
        print(f"Emp sal is {self.sal} Emp Room rent is : {room_rent}")

e1= emp() #parent class 
e1.Emp_data("Ravi",21) 

e2= emp_Job() #child class
e2.Emp_Expence(20000,10000)