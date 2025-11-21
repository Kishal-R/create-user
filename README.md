# Streamlit Auth Demo (Supabase + OTP email verification)

## Overview
This Streamlit app demonstrates a production-style authentication flow:
- Login with email + password
- Sign up with email, username, password + OTP email verification
- OTP stored hashed in Supabase and expires after 10 minutes
- Passwords hashed with bcrypt
- Uses Supabase (Postgres) for persistence

## Files
- streamlit_app.py - main app
- requirements.txt - Python dependencies
- .env.example - environment variables example
- schema.sql - SQL to create required tables

## Deployment notes
1. Create a Supabase project and run `schema.sql` in the SQL editor.
2. Create a SMTP (or transactional email) provider account (e.g., Sendgrid, Mailgun, Amazon SES).
3. Fill `.env` from `.env.example` and **never** expose your service role key publicly.
4. Deploy via Streamlit Cloud, Vercel (with streamlit-web), or any container where environment variables are secured.
5. In production, replace the SMTP sender with a reliable transactional email provider and implement stricter error handling, rate-limits, logging, and monitoring.
