# use PowerShell instead of sh:
set shell := ["powershell.exe", "-c"]
 
start:
    uvicorn app.main:app --reload