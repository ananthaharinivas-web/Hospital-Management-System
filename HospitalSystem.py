import sys
from HospitalData import Doctor_Registry, Patient_Database

print("=============================================================================")
print("\t\t**--- City Care Hospital Management Sim ---**")

while True:
    print("\n\n")
    print("\t\t=======---- Hospital Administration Dashboard ----=======")
    print("===========================================================================")
    print("1.) Register Patient & Assign Doctor")
    print("2.) Search Patient Profile")
    print("3.) Admit Patient to Room")
    print("4.) Discharge Patient")
    print("5.) Update Patient Details")
    print("6.) Total Patient Count")
    print("7.) View Doctor-wise Patient List")
    print("0.) Exit")
    
    try:
        choice = int(input("Enter Here : "))
    except ValueError:
        print("Invalid input. Please enter a valid menu number.")
        continue
        
    # 1. REGISTER PATIENT & ASSIGN DOCTOR
    if choice == 1:
        try:
            name = input("Enter Patient Name: ")
            age = int(input("Enter Age: "))
            
            print("\nAvailable Doctors and Current Workload:")
            doc_list = list(Doctor_Registry.keys())
            for i, doc in enumerate(doc_list, 1):
                print(f"[{i}] {doc} ({Doctor_Registry[doc]['Specialization']}) - Patients: {Doctor_Registry[doc]['Current_Patients']}/20")
            
            doc_choice = int(input("\nSelect Doctor Number: "))
            if doc_choice < 1 or doc_choice > len(doc_list):
                print("Error: Invalid Doctor Selection!")
                continue
                
            selected_doc = doc_list[doc_choice - 1]
            
            # Strict Capacity Check Validation (Max 20 Patients)
            if Doctor_Registry[selected_doc]["Current_Patients"] >= 20:
                print(f"Error: {selected_doc} is at full capacity (20 patients)! Choose another doctor.")
                print("================================================================")
                continue
                
            # Generate Unique 4-Digit Patient ID
            new_patient_id = max(Patient_Database.keys()) + 1 if Patient_Database else 5001
            
            # Update Local Data Models
            Patient_Database[new_patient_id] = {
                "Name": name,
                "Age": age,
                "Doctor": selected_doc,
                "Status": "Registered",
                "Room_No": "N/A"
            }
            Doctor_Registry[selected_doc]["Current_Patients"] += 1
            
            # Rewrite Python Database state directly to file
            with open("HospitalData.py", "w") as file:
                file.write("# HospitalData.py\n\n")
                file.write("Doctor_Registry = {\n")
                for doc, info in Doctor_Registry.items():
                    file.write(f'    "{doc}": {info},\n')
                file.write("}\n\n")
                
                file.write("Patient_Database = {\n")
                for p_id, info in Patient_Database.items():
                    file.write(f"    {p_id}: {{\n")
                    file.write(f'        "Name": "{info["Name"]}",\n')
                    file.write(f'        "Age": {info["Age"]},\n')
                    file.write(f'        "Doctor": "{info["Doctor"]}",\n')
                    file.write(f'        "Status": "{info["Status"]}",\n')
                    file.write(f'        "Room_No": "{info["Room_No"]}"\n')
                    file.write("    },\n")
                file.write("}\n")
                
            print(f"Successfully Registered! Patient ID: {new_patient_id} assigned to {selected_doc}")
            print("================================================================")
            
            with open("hospital_logs.txt", "a") as log_file:
                log_file.write(f"ID: {new_patient_id} | Registered | Name: {name} | Assigned: {selected_doc}\n")
                
        except ValueError:
            print("Invalid Input. Values must be numeric where required.")
            
    # 2. SEARCH PATIENT PROFILE
    elif choice == 2:
        search_query = input("Enter Patient Name or ID to search: ").lower()
        print("\n=== Patient Profiles Matching Query ===")
        found = False
        for p_id, info in Patient_Database.items():
            if search_query == str(p_id) or search_query in info["Name"].lower():
                print(f"Patient ID: {p_id}")
                print(f"Name: {info['Name']} | Age: {info['Age']}")
                print(f"Consulting Doctor: {info['Doctor']}")
                print(f"Current Status: {info['Status']} | Assigned Room: {info['Room_No']}")
                print("-" * 30)
                found = True
        if not found:
            print("No medical file registry matches that search query.")
        print("================================================================")
        
    # 3. ADMIT PATIENT TO ROOM
    elif choice == 3:
        try:
            p_id = int(input("Enter Patient ID to Admit: "))
            if p_id not in Patient_Database:
                print("Error: Patient ID not found!")
                continue
                
            if Patient_Database[p_id]["Status"] == "Admitted":
                print("Patient is already marked as Admitted.")
                continue
                
            room = input("Assign Ward/Room Number (e.g., 301C): ")
            Patient_Database[p_id]["Status"] = "Admitted"
            Patient_Database[p_id]["Room_No"] = room
            
            # Rewrite State Engine
            with open("HospitalData.py", "w") as file:
                file.write("# HospitalData.py\n\n")
                file.write("Doctor_Registry = {\n")
                for doc, info in Doctor_Registry.items():
                    file.write(f'    "{doc}": {info},\n')
                file.write("}\n\n")
                
                file.write("Patient_Database = {\n")
                for p_id_key, info in Patient_Database.items():
                    file.write(f"    {p_id_key}: {{\n")
                    file.write(f'        "Name": "{info["Name"]}",\n')
                    file.write(f'        "Age": {info["Age"]},\n')
                    file.write(f'        "Doctor": "{info["Doctor"]}",\n')
                    file.write(f'        "Status": "{info["Status"]}",\n')
                    file.write(f'        "Room_No": "{info["Room_No"]}"\n')
                    file.write("    },\n")
                file.write("}\n")
                
            print(f"Patient {p_id} has been admitted to Room {room} successfully.")
            print("================================================================")
            
            with open("hospital_logs.txt", "a") as log_file:
                log_file.write(f"ID: {p_id} | Admitted | Assigned Room: {room}\n")
                
        except ValueError:
            print("Invalid Input. Patient ID must be a numerical integer.")
            
    # 4. DISCHARGE PATIENT
    elif choice == 4:
        try:
            p_id = int(input("Enter Patient ID to Discharge: "))
            if p_id not in Patient_Database:
                print("Error: Patient ID not found!")
                continue
                
            if Patient_Database[p_id]["Status"] == "Discharged":
                print("Patient has already been discharged from this facility.")
                continue
                
            assigned_doc = Patient_Database[p_id]["Doctor"]
            Patient_Database[p_id]["Status"] = "Discharged"
            Patient_Database[p_id]["Room_No"] = "N/A"
            
            # Reduce doctor's live active patient count tracking load
            if Doctor_Registry[assigned_doc]["Current_Patients"] > 0:
                Doctor_Registry[assigned_doc]["Current_Patients"] -= 1
                
            # Rewrite State Engine
            with open("HospitalData.py", "w") as file:
                file.write("# HospitalData.py\n\n")
                file.write("Doctor_Registry = {\n")
                for doc, info in Doctor_Registry.items():
                    file.write(f'    "{doc}": {info},\n')
                file.write("}\n\n")
                
                file.write("Patient_Database = {\n")
                for p_id_key, info in Patient_Database.items():
                    file.write(f"    {p_id_key}: {{\n")
                    file.write(f'        "Name": "{info["Name"]}",\n')
                    file.write(f'        "Age": {info["Age"]},\n')
                    file.write(f'        "Doctor": "{info["Doctor"]}",\n')
                    file.write(f'        "Status": "{info["Status"]}",\n')
                    file.write(f'        "Room_No": "{info["Room_No"]}"\n')
                    file.write("    },\n")
                file.write("}\n")
                
            print(f"Patient {p_id} has been discharged. Workload reduced for {assigned_doc}.")
            print("================================================================")
            
            with open("hospital_logs.txt", "a") as log_file:
                log_file.write(f"ID: {p_id} | Discharged | Freed from workload of {assigned_doc}\n")
                
        except ValueError:
            print("Invalid Input. Patient ID must be an integer.")
            
    # 5. UPDATE PATIENT DETAILS
    elif choice == 5:
        try:
            p_id = int(input("Enter Patient ID to Update: "))
            if p_id not in Patient_Database:
                print("Error: Patient ID not found!")
                continue
                
            print("\nUpdating Profile Record details (Leave blank to keep current):")
            new_name = input(f"New Name [{Patient_Database[p_id]['Name']}]: ")
            new_age_str = input(f"New Age [{Patient_Database[p_id]['Age']}]: ")
            
            if new_name:
                Patient_Database[p_id]['Name'] = new_name
            if new_age_str:
                Patient_Database[p_id]['Age'] = int(new_age_str)
                
            # Rewrite State Engine
            with open("HospitalData.py", "w") as file:
                file.write("# HospitalData.py\n\n")
                file.write("Doctor_Registry = {\n")
                for doc, info in Doctor_Registry.items():
                    file.write(f'    "{doc}": {info},\n')
                file.write("}\n\n")
                
                file.write("Patient_Database = {\n")
                for p_id_key, info in Patient_Database.items():
                    file.write(f"    {p_id_key}: {{\n")
                    file.write(f'        "Name": "{info["Name"]}",\n')
                    file.write(f'        "Age": {info["Age"]},\n')
                    file.write(f'        "Doctor": "{info["Doctor"]}",\n')
                    file.write(f'        "Status": "{info["Status"]}",\n')
                    file.write(f'        "Room_No": "{info["Room_No"]}"\n')
                    file.write("    },\n")
                file.write("}\n")
                
            print(f"Patient profile ID {p_id} has been modified successfully.")
            print("================================================================")
        except ValueError:
            print("Invalid Input. Age modifications must be valid numeric values.")

    # 6. TOTAL PATIENT COUNT
    elif choice == 6:
        total = len(Patient_Database)
        active_admitted = sum(1 for info in Patient_Database.values() if info["Status"] == "Admitted")
        print(f"\n=== Hospital Census Audit ===")
        print(f"Total Database Registered Records: {total}")
        print(f"Currently Admitted Patients Occupying Beds: {active_admitted}")
        print("================================================================")
        
    # 7. VIEW DOCTOR-WISE PATIENT LIST
    elif choice == 7:
        print("\n=== Medical Case Allocation Lists ===")
        for doc in Doctor_Registry:
            print(f"\nDoctor: {doc} ({Doctor_Registry[doc]['Specialization']}) | Active Count: {Doctor_Registry[doc]['Current_Patients']}/20")
            print("-" * 50)
            has_patients = False
            for p_id, info in Patient_Database.items():
                if info["Doctor"] == doc and info["Status"] != "Discharged":
                    print(f"  -> ID: {p_id} | Patient: {info['Name']} | Status: {info['Status']} | Room: {info['Room_No']}")
                    has_patients = True
            if not has_patients:
                print("     No active un-discharged patients assigned.")
        print("================================================================")
        
    # 0. EXIT
    elif choice == 0:
        print("================================================================")
        print("\t\tSystem Core Shut Down. Safely Saved Database... ***---END---*** ")
        break
    else:
        print("Invalid Choice. Choose options between 0-7.")