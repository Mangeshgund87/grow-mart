from pathlib import Path
p=Path(r'c:\faiyaz\project\grow-mart\static\css\style.css')
s=p.read_text()
bal=0
maxbal=0
maxline=0
for i,line in enumerate(s.splitlines(),1):
    bal += line.count('{')-line.count('}')
    if bal>maxbal:
        maxbal=bal
        maxline=i
print('maxbal',maxbal,'at',maxline)
start=max(1,maxline-6)
end=maxline+6
lines=s.splitlines()
for i in range(start-1,end):
    print(f"{i+1:4}: {lines[i]}")
print('final balance',bal)
