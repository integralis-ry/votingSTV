# Election system: guide

This system allows for electronic vote counting using the Meek Single Transferrable Vote (STV). 

## Prerequisites:

- Python 3
    - Libraries: pandas, numpy, openpyxl
- Election file (in .xlsx format) in the same directory as the script
    - Column G: contains candidate rankings (separated by semicolons)
    - Column H: contains cutoff values for each ballot (after which candidate rankings are ignored)
    - The first row is automatically treated as headers
      - Automatic export from Microsoft Forms should make this correctly, as long as the template is used.

## Running the script:
1. Make sure the prerequisites are met
2. Modify the STV_script_meek.py file:
   
    - line 24: election_filename to the name of the election file
      - Default: Election form (test)(1-1).xlsx
    
    - line 25: candidates_to_choose to equal the number of candidates that will be elected in the election.
      - Default: 6
      
     - line 26: Random seed value to a randomly generated number which should be marked down. This is used for solving draws and thus is important for the reproducability of the election
        - Default: 42 (do change)
    
  
3. Run the STV_script_meek.py file
4. The script outputs election winners 
and an Audit log excel file
    - Before announcing the winners, check the audit log (and full output of the python file) and verify that nothing looks odd
    - **DO NOT DECLARE RESULTS IF THERE ARE ERRORS**  
