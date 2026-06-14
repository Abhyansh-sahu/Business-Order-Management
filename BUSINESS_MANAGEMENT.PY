import mysql.connector
from datetime import date 
import matplotlib.pyplot as plt
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="password",
    database="order_management"
)
cursor=conn.cursor()
product_list=['20-20 BUTTER(200G)','20-20 BUTTER(30+10G)','20-20 CASHEW (25G+10G)','20-20 CASHEW (50+20G)','20-20 CASHEW(200G)']
def edit_product():
    global product_list
    choice=int(input("pree\n1.Add product\n2.Remove product\nAny key to exit"))
    if choice==1:
        p=input("Enter a Product Name")
        product_list.append(p)
        return edit_product()
    elif choice==2:
        for i in product_list:
            print(i,'\n')
        p=input("Enter product name to remove")
        if p in product_list:
            product_list.remove(p)
            return edit_product()
        else:
            print("No poduct found")
            return edit_product()
    else:
        admin()
def Create_order():
    Shop=input("New Shop or not")
    if Shop=='Yes':
        return New_shop()
    else:
        pass
    while True:
        option=int(input("Verify through:\n1.Id\nAny to Exit"))
        if option==1:
            id=int(input('Enter id'))
            cursor.execute('select Area from shope where id=%s', (id,))
            data=cursor.fetchone()
            if data is not None:
                today= date.today()
                cursor.execute("insert into orders (Id, Area, Date) values (%s, %s, %s)", (id, data[0],today))
                print("Choice an product and for exit press ",len(product_list)+1)
                for i in range(len(product_list)):
                    print(i+1," ",product_list[i])
                store=''
                while True:
                    choice=int(input("Enter product number"))
                    if choice==len(product_list)+1:
                        if store=='':
                            cursor.execute("DELETE FROM orders where id=%s",(id,))
                            conn.commit()
                        else:   
                            cursor.execute("UPDATE orders SET item = %s WHERE Id = %s AND Date =%s",(store,id,today))
                            conn.commit()
                        print("Thanks")
                        return worker()
                    elif choice>len(product_list):
                        print("enter valid option")
                    else:
                        qut=int(input("Enter quantity"))
                        store+=product_list[choice-1]+'-'+str(qut)+','
        else:
            return worker()
def New_shop ():
    print("Thanks for becoming a new partner\n Enter your detail for Registration")
    Area=input("Enter an Area")
    Id=int(input("Enter your Id"))
    shop_name=input("Enter your shope Name")
    cont_1=int(input("Enter phone Number"))
    cont_1=str(cont_1)
    cont_2=int(input("Enter whatshap Number"))
    cont_2=str(cont_2)
    cursor.execute('Insert into shope values(%s,%s,%s,%s,%s)',(Area, Id, shop_name, cont_1, cont_2))
    conn.commit()
    return worker()
def See_order(user='None'):
    if user=='worker':
        id=int(input("Enter id to see all orders\n"))
        cursor.execute('select * from orders where Id=%s',(id,))
        data=cursor.fetchall()
        for i in data:
            print(i)
        return worker()
    else:
        type=int(input("Press\n1. See Shope\n2. See Order\n Any To exit\n"))
        if type==1:
            cursor.execute("Select * from shope")
            data=cursor.fetchall()
            for i in data:
                print(i)
        elif type==2:
            cursor.execute("Select * from orders")
            data=cursor.fetchall()
            for i in data:
                print(i)
        else:
            return admin()
        return admin()
def Edit_order(user='None'):
    if user=='worker':
        print("You can only edit latest one and items only")
        id=int(input("Enter id of shope"))
        cursor.execute('select * from orders where id=%s order by date desc',(id,))
        da=cursor.fetchall()
        data=da[0]
        date=data[3]
        if data is not None:
            print("Choice an product and for exit press ",len(product_list)+1)
            for i in range(len(product_list)):
                print(i+1," ",product_list[i])
            store=''
            while True:
                choice=int(input("Enter product number"))
                if choice==len(product_list)+1:
                    if store=='':
                        cursor.execute("DELETE FROM orders where id=%s",(id,))
                        conn.commit()
                    else:   
                        cursor.execute("UPDATE orders SET item = %s WHERE Id = %s",(store,id))
                        conn.commit()
                    print("Thanks")
                    return worker()
                elif choice>len(product_list):
                    print("enter valid option")
                else:
                    qut=int(input("Enter quantity"))
                    store+=product_list[choice-1]+'-'+str(qut)+','
        else:
            return worker()
    else:
        print("""
        1. Edit Shop
        2. Edit Order
        3. Delete Shop
        4. Delete Order
        5. Back
        """)
        option = int(input("Enter choice: "))
        if option == 1:
            shop_id = int(input("Enter Shop Id: "))
            print("""
            1. Edit Area
            2. Edit Shop Name
            3. Edit Contact Number
            4. Edit Whatsapp Number
            """)
            ch = int(input("Enter choice: "))
            if ch == 1:
                area = input("Enter New Area: ")
                cursor.execute("UPDATE shope SET Area=%s WHERE Id=%s",(area, shop_id))
            elif ch == 2:
                name = input("Enter New Shop Name: ")
                cursor.execute("UPDATE shope SET sh_na=%s WHERE Id=%s",(name, shop_id))
            elif ch == 3:
                contact = input("Enter New Contact Number: ")
                cursor.execute("UPDATE shope SET cont_num=%s WHERE Id=%s",(contact, shop_id))
            elif ch == 4:
                whatsapp = input("Enter New Whatsapp Number: ")
                cursor.execute("UPDATE shope SET what_num=%s WHERE Id=%s",(whatsapp, shop_id))
            conn.commit()
            print("Shop Updated Successfully")
            return admin()
        elif option == 2:
            id = int(input("Enter Order Id: "))
            print("Choice an product and for exit press ",len(product_list)+1)
            for i in range(len(product_list)):
                print(i+1," ",product_list[i])
            store=''
            while True:
                choice=int(input("Enter product number"))
                if choice==len(product_list)+1:
                    if store=='':
                        return admin()
                    else:   
                        cursor.execute("UPDATE orders SET item = %s WHERE Id = %s",(store,id))
                        conn.commit()
                    print("Thanks")
                    return worker()
                elif choice>len(product_list):
                    print("enter valid option")
                else:
                    qut=int(input("Enter quantity"))
                    store+=product_list[choice-1]+'-'+str(qut)+','
        elif option == 3:
            shop_id = int(input("Enter Shop Id: "))
            cursor.execute("DELETE FROM shope WHERE Id=%s",(shop_id,))
            conn.commit()
            print("Shop Deleted Successfully")
            return admin()
        elif option == 4:
            order_id = int(input("Enter Order Id: "))
            while True:
                    date=input("Enter date in formate 'YYYY-MM-DD'")
                    test=date.split('-')
                    if test[0]=='2026' and (int(test[1])>=1 and int(test[1])<=12) and (int(test[2])>0 and int(test[2])<32):
                        cursor.execute("insert into orders (Id, Area, Date) values (%s, %s, %s)", (id, data[0], date))
                        break
                    else:
                        pass
            cursor.execute("DELETE FROM orders WHERE Id=%s and Date=%s",(order_id, date))
            conn.commit()
            print("Order Deleted Successfully")
            return admin()
        else:
            return admin()
def Analysi():
    print("1.Orders by Id within Date Range\n2. Orders by Area within Date Range\n3. Product Demand Report\n4. Back")
    option = int(input("Enter choice: "))
    if option == 1:
        shop_id = int(input("Enter Shop Id: "))
        start = input("Start Date (YYYY-MM-DD): ")
        end = input("End Date (YYYY-MM-DD): ")
        cursor.execute("""
        SELECT *
        FROM orders
        WHERE Id=%s
        AND Date BETWEEN %s AND %s
        """,(shop_id,start,end))
        data = cursor.fetchall()
        for row in data:
            print(row)
        return admin()
    elif option == 2:
        area = input("Enter Area: ")
        start = input("Start Date (YYYY-MM-DD): ")
        end = input("End Date (YYYY-MM-DD): ")
        cursor.execute("""SELECT * FROM orders WHERE Area=%s AND Date BETWEEN %s AND %s""",(area,start,end))
        data = cursor.fetchall()
        for row in data:
            print(row)
        return admin()
    elif option == 3:
        start = input("Start Date (YYYY-MM-DD): ")
        end = input("End Date (YYYY-MM-DD): ")
        cursor.execute(
            "SELECT item FROM orders WHERE Date BETWEEN %s AND %s",
            (start, end)
        )
        rows = cursor.fetchall()
        demand = {}
        for row in rows:
            if row[0] is None:
                continue
            split_1 = row[0].split(',')
            for j in split_1:
                if j == '':
                    continue
                split_2 = j.rsplit('-', 1)
                product = split_2[0]
                qty = int(split_2[1])
                if product not in demand:
                    demand[product] = qty
                else:
                    demand[product] += qty
        print(demand)
        plt.pie(
            demand.values(),
            labels=demand.keys(),
            autopct='%1.1f%%'
        )
        plt.title("Product Demand")
        plt.show()
        return admin()
    else:
        return admin()
def admin ():
    type=int(input("Press\n1. See order & Shopes\n2.Edit Orde\n3.Analysi\n4.Edit product\nAny key to Go to login Page\n"))
    if type==1:
        return See_order()
    elif type==2:
        return Edit_order(user='admin')
    elif type==3:
        return Analysi()
    elif type==4:
        return edit_product()
    else:
        return login()
def worker():
    option=int(input("Menu :\n 1. Create Order\n2. See Order\n3.Edit Order\n4. Go to login page"))
    if option==1:
        return Create_order()
    elif option==2:
        return See_order(user='worker')
    elif option==3:
        return Edit_order(user='worker')
    else:
        return login()
def login ():     # Login System for worker and admin
    while True:
        user=input("Enter user_id")
        password=input("Enter password")
        if user=='admin' and password=='admin':
            return admin()
        elif user=='worker' and password=='worker':
            return worker()
        else:
            print("Enter valid user_id and password")
            pass
login()