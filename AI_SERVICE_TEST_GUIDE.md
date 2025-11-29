# AI Service Manual Testing Guide

## Prerequisites
1. Make sure Ollama is running: `ollama serve`
2. Start the backend server: `python start_server.py`

## Test 1: Health Check
```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/health" -Method GET
```

**Expected Result:** Status 200, JSON response with `"status": "healthy"`

---

## Test 2: Improve Profile Answer (AI Endpoint)

### Step 1: Get an authentication token
```powershell
$response = Invoke-WebRequest -Uri "http://localhost:5000/api/auth/signup" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"email":"ai_test@test.com","password":"password123"}'

$token = ($response.Content | ConvertFrom-Json).token
```

### Step 2: Test the improve answer endpoint
```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/profile/ai/improve-answer" `
  -Method POST `
  -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" `
  -Body '{"question":"What is your ideal Sunday?","answer":"sleeping and eating"}'
```

**Expected Result:** 
- Status 200
- JSON with `original`, `improved`, and `question` fields
- If Ollama is running: `improved` will be a better version of the answer
- If Ollama is offline: `improved` will be the same as `original` (fallback)

---

## Test 3: Icebreakers Endpoint

### Step 1: Create two users and match them

```powershell
# User A
$responseA = Invoke-WebRequest -Uri "http://localhost:5000/api/auth/signup" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"email":"userA@test.com","password":"password123"}'

$tokenA = ($responseA.Content | ConvertFrom-Json).token
$userA_id = ($responseA.Content | ConvertFrom-Json).user.id

# User B
$responseB = Invoke-WebRequest -Uri "http://localhost:5000/api/auth/signup" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"email":"userB@test.com","password":"password123"}'

$tokenB = ($responseB.Content | ConvertFrom-Json).token
$userB_id = ($responseB.Content | ConvertFrom-Json).user.id

# Create profiles
Invoke-WebRequest -Uri "http://localhost:5000/api/profile/create" `
  -Method POST `
  -Headers @{ Authorization = "Bearer $tokenA" } `
  -ContentType "application/json" `
  -Body '{"name":"Alice","age":25,"gender":"female","looking_for":"male","interests":["Coding","Coffee"]}'

Invoke-WebRequest -Uri "http://localhost:5000/api/profile/create" `
  -Method POST `
  -Headers @{ Authorization = "Bearer $tokenB" } `
  -ContentType "application/json" `
  -Body '{"name":"Bob","age":26,"gender":"male","looking_for":"female","interests":["Gaming","Pizza"]}'

# Match them (A likes B)
Invoke-WebRequest -Uri "http://localhost:5000/api/matches/action" `
  -Method POST `
  -Headers @{ Authorization = "Bearer $tokenA" } `
  -ContentType "application/json" `
  -Body "{`"target_user_id`":$userB_id,`"action`":`"like`"}"

# B likes A (creates match)
$matchResponse = Invoke-WebRequest -Uri "http://localhost:5000/api/matches/action" `
  -Method POST `
  -Headers @{ Authorization = "Bearer $tokenB" } `
  -ContentType "application/json" `
  -Body "{`"target_user_id`":$userA_id,`"action`":`"like`"}"

$match_id = ($matchResponse.Content | ConvertFrom-Json).match.id
```

### Step 2: Get icebreakers
```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/matches/$match_id/icebreakers" `
  -Method GET `
  -Headers @{ Authorization = "Bearer $tokenA" }
```

**Expected Result:**
- Status 200
- JSON with `icebreakers` array containing 3 conversation starters
- If Ollama is running: AI-generated personalized icebreakers
- If Ollama is offline: Generic fallback icebreakers

---

## Quick Test (All-in-One)

Save this as `test_ai.ps1` and run it:

```powershell
# Quick AI Service Test
Write-Host "Testing AI Service..." -ForegroundColor Cyan

# 1. Health check
Write-Host "`n[1] Health Check..." -ForegroundColor Yellow
$health = Invoke-WebRequest -Uri "http://localhost:5000/api/health"
Write-Host "✅ Server is running" -ForegroundColor Green

# 2. Signup and test improve answer
Write-Host "`n[2] Testing Improve Answer..." -ForegroundColor Yellow
$signup = Invoke-WebRequest -Uri "http://localhost:5000/api/auth/signup" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"email":"quicktest@test.com","password":"password123"}'

$token = ($signup.Content | ConvertFrom-Json).token

$improve = Invoke-WebRequest -Uri "http://localhost:5000/api/profile/ai/improve-answer" `
  -Method POST `
  -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" `
  -Body '{"question":"Ideal Sunday?","answer":"sleep"}'

$result = $improve.Content | ConvertFrom-Json
Write-Host "Original: $($result.original)" -ForegroundColor White
Write-Host "Improved: $($result.improved)" -ForegroundColor Green

if ($result.original -eq $result.improved) {
    Write-Host "ℹ️  AI is offline - using fallback" -ForegroundColor Yellow
} else {
    Write-Host "🤖 AI successfully improved the answer!" -ForegroundColor Green
}

Write-Host "`n✅ All tests completed!" -ForegroundColor Green
```

---

## Troubleshooting

### "Connection refused" error
- Make sure the server is running: `python start_server.py`
- Check the server is on port 5000

### AI responses are slow
- This is normal for Ollama - first request can take 30-60 seconds
- Subsequent requests will be faster

### AI returns same text (fallback)
- Ollama might not be running: `ollama serve`
- Check Ollama is accessible: `curl http://localhost:11434/api/tags`
- The model might not be loaded: `ollama run llama2:7b-chat-q4_0`
