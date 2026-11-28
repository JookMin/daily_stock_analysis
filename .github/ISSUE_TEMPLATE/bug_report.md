---
name: Bug 보고 / Bug Report
about: 문제를 보고하여 개선을 도와주세요 / Report a problem to help us improve
title: '[Bug] '
labels: bug
assignees: ''
---

<!--
한국어 사용자는 아래 양식을 바로 작성해 주세요.
English users: fill in the English fields below (marked with 🌐).
-->

## ⚠️ 제출 전 필독 / Before You Submit

이미 수정된 문제가 중복 보고되지 않도록, 최신 버전으로 업데이트했는지 확인한 후 Issue를 제출해 주세요.  
Please confirm you are on the latest version before filing, to avoid duplicate reports of already-fixed issues.

## 버전 확인 / Version Check(필수 / Required)
- [ ] 최신 코드로 동기화했습니다 / I am on the latest commit (Fork users: Sync fork first, then re-run Actions)
- 코드 버전 / Commit hash:
  - 로컬 / Local: `git rev-parse --short HEAD` → ______
  - GitHub Actions: commit hash shown at the top of the workflow log → ______

## 문제 설명 / Problem Description

겪고 있는 문제를 간단명료하게 설명해 주세요.  
Briefly describe the problem.

## 재현 단계 / Reproduction Steps

1. 명령 실행 / Run command '...'
2. 설정 / Config '...'
3. 확인 / View '...'
4. 오류 발생 / Error occurs

## 기대 동작 / Expected Behavior

기대한 동작을 설명해 주세요.  
Describe what you expected to happen.

## 실제 동작 / Actual Behavior

실제로 발생한 동작을 설명해 주세요.  
Describe what actually happened.

## 오류 로그 / Error Logs

```
Paste relevant error logs here
```

## 환경 정보 / Environment

- 운영 체제 / OS: [e.g. Ubuntu 22.04 / Windows 11 / macOS 14]
- Python 버전 / Python version: [e.g. 3.11]
- 실행 방식 / Run mode: [Local / Docker / GitHub Actions]
- 관련 설정 / Relevant config:
  - GEMINI_MODEL / AI model: 
  - 데이터 소스 / Data source: 

## 기타 정보 / Additional Context

문제와 관련된 기타 정보나 스크린샷을 추가해 주세요.  
Add any other context or screenshots about the problem.
