Open PowerShell

cd C:\FamilyPresenceAI

code .

Get-ChildItem

Get-ChildItem backend


git status

New-Item -ItemType Directory -Force hardware


New-Item -ItemType Directory -Force research


New-Item -ItemType Directory -Force docs\privacy


New-Item -ItemType Directory -Force docs\clinical


git add -- readme.txt
git commit -m "Initial commit"
git remote add origin https://github.com/parmis1-collab/FamilyPresenceAI.git
git push -u origin master


Get-Content backend\companion_personality.json -Raw | ConvertFrom-Json

git add docs/product-brief.md

git add backend/companion_personality.json

git add research/interview-questions.md

git commit -m "Define loneliness-first Sunny companion"

git add -- readme.txt
git commit -m "Initial commit"
git remote add origin https://github.com/parmis1-collab/FamilyPresenceAI.git
git push -u origin master

PS C:\FamilyPresenceAI> git remote -v
origin  https://github.com/parmis1-collab/FamilyPresenceAI.git (fetch)
origin  https://github.com/parmis1-collab/FamilyPresenceAI.git (push)
PS C:\FamilyPresenceAI>

