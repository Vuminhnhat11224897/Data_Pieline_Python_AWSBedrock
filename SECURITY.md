# 🔐 Security Guidelines

## Environment Variables & Secrets Management

### ⚠️ NEVER commit sensitive information to Git!

### Files that contain secrets (already in .gitignore):
- `.env` - Main environment file
- `config/secrets.yaml` - Secret configuration files
- `**/db_config.yaml` - Database configuration with credentials
- `**/aws_config.yaml` - AWS configuration files
- `*.key`, `*.pem` - Private keys and certificates

## Setup Instructions

### 1. Create your environment file
```bash
cp .env.example .env
```

### 2. Fill in your actual values
Edit `.env` with your real credentials:
- Database passwords
- AWS access keys
- API keys
- Encryption keys

### 3. Verify .gitignore is working
Before committing, check that sensitive files are ignored:
```bash
git status
# Should NOT show .env or other secret files
```

## Database Security

### Current Configuration Location
- File: `bronze/config/db_config.yaml`
- **Status: Contains hardcoded credentials** ⚠️

### Recommended: Move to Environment Variables
Update `postgres_connector.py` to use environment variables instead:

```python
import os
from dotenv import load_dotenv

load_dotenv()

config = {
    'postgres': {
        'host': os.getenv('DB_HOST'),
        'port': os.getenv('DB_PORT'),
        'database': os.getenv('DB_NAME'),
        'user': os.getenv('DB_USER'),
        'password': os.getenv('DB_PASSWORD')
    }
}
```

## AWS Security

### Best Practices:
1. **Use IAM roles** when running on AWS infrastructure
2. **Use temporary credentials** when possible
3. **Rotate access keys** regularly
4. **Follow principle of least privilege**

### Recommended IAM Policy (minimal permissions):
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "s3:GetObject",
                "s3:PutObject",
                "s3:ListBucket"
            ],
            "Resource": [
                "arn:aws:s3:::your-bucket-name",
                "arn:aws:s3:::your-bucket-name/*"
            ]
        },
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:InvokeModel"
            ],
            "Resource": "arn:aws:bedrock:*:*:model/*"
        }
    ]
}
```

## Data Security

### Sensitive Data Files (already ignored):
- Raw CSV/Parquet files with personal data
- Database dumps
- Processed data files
- Log files (may contain sensitive info)

### Keep Only:
- Sample data (prefixed with `sample_`, `example_`, `demo_`)
- Schema definitions
- Configuration templates

## Pre-commit Checklist

Before committing changes:

- [ ] Check `git status` - no `.env` files
- [ ] Check `git status` - no credential files
- [ ] Check `git status` - no large data files
- [ ] Review diff for accidentally included secrets
- [ ] Test with `.env.example` values work

## Emergency: If Secrets Were Committed

If you accidentally committed secrets:

### 1. Immediate Actions:
```bash
# Remove from latest commit
git reset --soft HEAD~1
git reset HEAD .env  # unstage the file
git commit -m "Remove accidental secret commit"

# Or use git-filter-branch for history rewrite
git filter-branch --force --index-filter 'git rm --cached --ignore-unmatch .env' --prune-empty --tag-name-filter cat -- --all
```

### 2. Rotate Compromised Credentials:
- Change database passwords
- Regenerate AWS access keys
- Update API keys
- Notify team members

### 3. Force push (if safe):
```bash
git push --force-with-lease origin main
```

## Security Tools

### Recommended tools to install:

#### git-secrets (prevents committing secrets)
```bash
git secrets --install
git secrets --register-aws
```

#### pre-commit hooks
```bash
pip install pre-commit
pre-commit install
```

#### Environment validation
```bash
pip install python-dotenv
```

## Contact

If you discover a security issue:
1. **DO NOT** create a public GitHub issue
2. Contact the team lead directly
3. Follow responsible disclosure practices

---

**Remember: Security is everyone's responsibility! 🛡️**