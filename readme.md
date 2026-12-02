# Election system: guide

This system allows for somewhat easier vote counting using the Meek Single Transferrable Vote (STV). 
Vote counters are meant to transfer the data from paper ballots to an excel file and then run the election script. 

Votecounters can; however, choose to count the votes using a different tool or even by hand (they don't have to use this script). 
Votecounters are responsible for validating the results of the program.

## How to:
1. Download this GitHub repo onto your computer and extract the archive.
2. Make sure you have Python 3 (along with libraries pandas, numpy, and openpyxl) installed. 
  - If you've done the programming courses, you probably have VSCode installed. In that case, you should be able to skip installing libraries (as long as you run the script in VSCode).
3. Open the "Election_data.xlsx" Excel file and fill it according to the instructions below, remember to save the file and close it. 
4. In "STV_script_meek.py", Change the number on line 25 to the number of candidates elected (likely 10), and the seed number on line 26 to a randomly generated number.
5. Run the "STV_script_meek.py" script and verify the results. Also check the now created Election Audit log.
  -  **DO NOT DECLARE RESULTS IF THERE ARE ERRORS**  

## Filling the excel spreadsheet
- (optional) make abbreviations of all the candidates names (E.g. Jane Doe = JD) to save a significant amount of time when filling in the names.
  - If two people have the same abbreviations, use something else. There are no length limits.
  - Only use characters from a-z (capitalized or not capitalized, but be consistant. **Capitalization matters, e.g. a and A are counted as different characters**)

- Add the data to the first column of the "Election_data.xlsx" spreadsheet. Each ballot corresponds to one row (one ballot per cell).
  - Leave the first cell as is (Ballot header)
  - No cells outside column A should contain any data

- Each ballot is added as names (abbreviations) separated by semicolons, e.g. a ballot "1. Jane Doe, 2. Matti Meiläinen, 3. Test Person" should be written as (without quotation marks) "JD;MM;TP"
  - Do not add spaces or any other characters besides letters and semicolons
    - Cells that contain spaces will show up as orange
  - Do not add a semicolon at the end of the ballot (after last candidate)
    - Cells containing a semicolon at the end will show up as orange

- Be careful of Excel autocompleting cells
  - Can be turned off in File > Options > Advanced > Editing options > Enable Autocomplete (uncheck)

