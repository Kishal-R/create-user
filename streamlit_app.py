# # # import streamlit as st
# # # from supabase import create_client, Client
# # # from datetime import datetime, timedelta
# # # import os
# # # import re
# # # import smtplib
# # # import random
# # # import hashlib
# # # import bcrypt
# # # from dotenv import load_dotenv
# # #
# # # load_dotenv()
# # #
# # # # ------------------ CONFIG ------------------
# # # # These must be set in your environment or .env file before running.
# # # SUPABASE_URL = os.getenv("SUPABASE_URL", "")
# # # SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")  # service-role is required for server-side inserts (secure this)
# # # SMTP_HOST = os.getenv("SMTP_HOST", "")
# # # SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
# # # SMTP_USER = os.getenv("SMTP_USER", "")
# # # SMTP_PASS = os.getenv("SMTP_PASS", "")
# # # FROM_EMAIL = os.getenv("FROM_EMAIL", SMTP_USER)
# # #
# # # if not SUPABASE_URL or not SUPABASE_KEY:
# # #     st.error("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set in environment variables.")
# # #     st.stop()
# # #
# # # supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
# # #
# # # # ------------------ UTILITIES ------------------
# # # EMAIL_REGEX = re.compile(r\"^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$\")
# # #
# # # def is_valid_email(email: str) -> bool:
# # #     return bool(EMAIL_REGEX.match(email))
# # #
# # # def hash_password(plain: str) -> str:
# # #     salt = bcrypt.gensalt()
# # #     return bcrypt.hashpw(plain.encode(), salt).decode()
# # #
# # # def verify_password(plain: str, hashed: str) -> bool:
# # #     try:
# # #         return bcrypt.checkpw(plain.encode(), hashed.encode())
# # #     except Exception:
# # #         return False
# # #
# # # def send_otp_via_smtp(recipient_email: str, otp: str) -> bool:
# # #     # Minimal SMTP sender. In production consider transactional email providers (Sendgrid, Mailgun, SES).
# # #     try:
# # #         server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10)
# # #         server.starttls()
# # #         server.login(SMTP_USER, SMTP_PASS)
# # #         subject = \"Your verification OTP\"
# # #         body = f\"Your verification OTP is: {otp}. It expires in 10 minutes.\"
# # #         msg = f\"From: {FROM_EMAIL}\\r\\nTo: {recipient_email}\\r\\nSubject: {subject}\\r\\n\\r\\n{body}\"
# # #         server.sendmail(FROM_EMAIL, [recipient_email], msg)
# # #         server.quit()
# # #         return True
# # #     except Exception as e:
# # #         st.error(f\"Failed to send OTP: {e}\")
# # #         return False
# # #
# # # def create_otp_for_email(email: str, otp: str, expire_minutes: int = 10):
# # #     expires_at = (datetime.utcnow() + timedelta(minutes=expire_minutes)).isoformat()
# # #     # Store OTP in Supabase table `email_otps` with columns: id, email, otp_hash, expires_at, created_at
# # #     otp_hash = hashlib.sha256(otp.encode()).hexdigest()
# # #     data = {
# # #         "email": email,
# # #         "otp_hash": otp_hash,
# # #         "expires_at": expires_at
# # #     }
# # #     supabase.table("email_otps").insert(data).execute()
# # #
# # # def check_otp(email: str, otp: str) -> bool:
# # #     # fetch the latest non-expired OTP for this email
# # #     now = datetime.utcnow().isoformat()
# # #     resp = supabase.table("email_otps").select("*").eq("email", email).gt("expires_at", now).order("created_at", {"ascending": False}).limit(1).execute()
# # #     if resp.error or not resp.data:
# # #         return False
# # #     record = resp.data[0]
# # #     otp_hash = hashlib.sha256(otp.encode()).hexdigest()
# # #     return otp_hash == record.get("otp_hash")
# # #
# # # # ------------------ SUPABASE HELPERS ------------------
# # # def get_user_by_email(email: str):
# # #     resp = supabase.table("users").select("*").eq("email", email).limit(1).execute()
# # #     if resp.error or not resp.data:
# # #         return None
# # #     return resp.data[0]
# # #
# # # def create_user(email: str, username: str, password_hash: str):
# # #     data = {
# # #         "email": email,
# # #         "username": username,
# # #         "password_hash": password_hash,
# # #         "is_verified": True,
# # #         "created_at": datetime.utcnow().isoformat()
# # #     }
# # #     resp = supabase.table("users").insert(data).execute()
# # #     return resp
# # #
# # # # ------------------ UI ------------------
# # # st.set_page_config(page_title=\"Auth Demo with Supabase\", layout=\"wide\")
# # # st.markdown(\"\"\"\n<style>\n.top-right {position: fixed; top: 12px; right: 18px;}\n</style>\n\"\"\", unsafe_allow_html=True)
# # #
# # # # Persistent session state for simple session handling
# # # if "user" not in st.session_state:
# # #     st.session_state.user = None
# # #
# # # # Landing / Auth page
# # # st.title(\"Welcome — Please log in\")
# # # col1, col2 = st.columns([1, 1])
# # #
# # # with col1:
# # #     with st.form(\"login_form\"):
# # #         st.subheader(\"Login\")
# # #         login_email = st.text_input(\"Email\").strip()
# # #         login_password = st.text_input(\"Password\", type=\"password\")
# # #         login_submit = st.form_submit_button(\"Login\")
# # #         if login_submit:
# # #             if not login_email or not login_password:
# # #                 st.error(\"Please provide both email and password.\")
# # #             else:
# # #                 user = get_user_by_email(login_email)
# # #                 if not user:
# # #                     st.error(\"No account found with that email. Please sign up.\")
# # #                 else:
# # #                     if not verify_password(login_password, user.get(\"password_hash\")):
# # #                         st.error(\"Invalid password.\")
# # #                     else:
# # #                         st.session_state.user = {\"email\": user.get(\"email\"), \"username\": user.get(\"username\")}
# # #                         st.success(\"Logged in successfully!\")
# # #                         st.experimental_rerun()
# # #
# # # with col2:
# # #     with st.form(\"signup_form\"):
# # #         st.subheader(\"Sign up\")
# # #         signup_email = st.text_input(\"Email (to receive OTP)\", key=\"su_email\").strip()
# # #         signup_username = st.text_input(\"Username\", key=\"su_username\").strip()
# # #         signup_password = st.text_input(\"Password\", type=\"password\", key=\"su_password\")
# # #         signup_confirm = st.text_input(\"Confirm password\", type=\"password\", key=\"su_confirm\")
# # #         send_otp = st.form_submit_button(\"Send OTP & Create Account\")
# # #         if send_otp:
# # #             # validations
# # #             if not signup_email or not signup_username or not signup_password or not signup_confirm:
# # #                 st.error(\"All fields are required.\")
# # #             elif signup_password != signup_confirm:
# # #                 st.error(\"Passwords do not match.\")
# # #             elif len(signup_password) < 8:
# # #                 st.error(\"Password must be at least 8 characters.\")
# # #             elif not is_valid_email(signup_email):
# # #                 st.error(\"Please enter a valid email address.\")
# # #             elif get_user_by_email(signup_email):
# # #                 st.error(\"An account with this email already exists. Please log in.\")
# # #             else:
# # #                 # generate OTP, store hashed OTP, email OTP
# # #                 otp = f\"{random.randint(100000, 999999)}\"
# # #                 created = send_otp_via_smtp(signup_email, otp)
# # #                 if created:
# # #                     create_otp_for_email(signup_email, otp, expire_minutes=10)
# # #                     st.success(\"OTP sent to your email. Please enter the OTP below to verify and complete signup.\")
# # #                     st.session_state.pending_signup = {
# # #                         "email": signup_email,
# # #                         "username": signup_username,
# # #                         "password": signup_password
# # #                     }
# # #
# # # # OTP verification area (only displayed if pending_signup exists)
# # # if st.session_state.get(\"pending_signup\"):
# # #     st.markdown(\"---\")
# # #     st.subheader(\"Verify email with OTP to complete signup\")
# # #     otp_input = st.text_input(\"Enter OTP sent to your email\", key=\"otp_input\")
# # #     verify_btn = st.button(\"Verify & Create Account\")
# # #     if verify_btn:
# # #         pending = st.session_state.pending_signup
# # #         if not otp_input:
# # #             st.error(\"Please enter the OTP.\")
# # #         elif check_otp(pending[\"email\"], otp_input):
# # #             # create user
# # #             hashed = hash_password(pending[\"password\"])
# # #             create_user(pending["email"], pending["username"], hashed)
# # #             st.success(\"Account created successfully! Please login.\")
# # #             del st.session_state.pending_signup
# # #             st.experimental_rerun()
# # #         else:
# # #             st.error(\"Invalid or expired OTP. Try signing up again.\")
# # #
# # # # If logged in, show welcome page
# # # if st.session_state.user:
# # #     username = st.session_state.user.get(\"username\")
# # #     # top-right username + logout
# # #     st.markdown(f\"<div class='top-right'><b>{username}</b> — <a href='#' id='logout'>Logout</a></div>\", unsafe_allow_html=True)
# # #     st.subheader(f\"Welcome, {username}!\")\n    \n    if st.button(\"Logout\"):\n        st.session_state.user = None\n        st.success(\"Logged out.\")\n        st.experimental_rerun()\n
# #
# #
# # # streamlit_app.py
# # import streamlit as st
# # from supabase import create_client, Client
# # from datetime import datetime, timedelta
# # import os
# # import re
# # import smtplib
# # import random
# # import hashlib
# # import bcrypt
# # from dotenv import load_dotenv
# #
# # load_dotenv()
# #
# # # ------------------ CONFIG ------------------
# # # These must be set in your environment or .env file before running.
# # SUPABASE_URL = os.getenv("SUPABASE_URL", "")
# # SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")  # service-role is required for server-side inserts (secure this)
# # SMTP_HOST = os.getenv("SMTP_HOST", "")
# # SMTP_PORT = int(os.getenv("SMTP_PORT", 587) or 587)
# # SMTP_USER = os.getenv("SMTP_USER", "")
# # SMTP_PASS = os.getenv("SMTP_PASS", "")
# # FROM_EMAIL = os.getenv("FROM_EMAIL", SMTP_USER)
# #
# # # Basic env check
# # if not SUPABASE_URL or not SUPABASE_KEY:
# #     st.error("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set in environment variables.")
# #     st.stop()
# #
# # # create supabase client (server-side)
# # try:
# #     supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
# # except Exception as e:
# #     st.error(f"Failed to create Supabase client: {e}")
# #     st.stop()
# #
# # # ------------------ UTILITIES ------------------
# # EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
# #
# # def is_valid_email(email: str) -> bool:
# #     return bool(EMAIL_REGEX.match(email))
# #
# # def hash_password(plain: str) -> str:
# #     salt = bcrypt.gensalt()
# #     return bcrypt.hashpw(plain.encode(), salt).decode()
# #
# # def verify_password(plain: str, hashed: str) -> bool:
# #     try:
# #         return bcrypt.checkpw(plain.encode(), hashed.encode())
# #     except Exception:
# #         return False
# #
# # def send_otp_via_smtp(recipient_email: str, otp: str) -> bool:
# #     """
# #     Minimal SMTP sender. Use transactional email providers for production.
# #     """
# #     if not (SMTP_HOST and SMTP_USER and SMTP_PASS):
# #         st.error("SMTP configuration is missing. Check SMTP_HOST, SMTP_USER, SMTP_PASS in your .env")
# #         return False
# #     try:
# #         server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10)
# #         server.starttls()
# #         server.login(SMTP_USER, SMTP_PASS)
# #         subject = "Your verification OTP"
# #         body = f"Your verification OTP is: {otp}. It expires in 10 minutes."
# #         msg = f"From: {FROM_EMAIL}\r\nTo: {recipient_email}\r\nSubject: {subject}\r\n\r\n{body}"
# #         server.sendmail(FROM_EMAIL, [recipient_email], msg)
# #         server.quit()
# #         return True
# #     except Exception as e:
# #         st.error(f"Failed to send OTP: {e}")
# #         return False
# #
# # def create_otp_for_email(email: str, otp: str, expire_minutes: int = 10):
# #     expires_at = (datetime.utcnow() + timedelta(minutes=expire_minutes)).isoformat()
# #     otp_hash = hashlib.sha256(otp.encode()).hexdigest()
# #     data = {
# #         "email": email,
# #         "otp_hash": otp_hash,
# #         "expires_at": expires_at
# #     }
# #     try:
# #         supabase.table("email_otps").insert(data).execute()
# #     except Exception as e:
# #         st.error(f"Failed to store OTP in database: {e}")
# #
# # def check_otp(email: str, otp: str) -> bool:
# #     now = datetime.utcnow().isoformat()
# #     try:
# #         # fetch most recent non-expired otp
# #         resp = (
# #             supabase.table("email_otps")
# #             .select("*")
# #             .eq("email", email)
# #             .gt("expires_at", now)
# #             .order("created_at", desc=True)
# #             .limit(1)
# #             .execute()
# #         )
# #     except Exception:
# #         return False
# #
# #     if resp.error or not resp.data:
# #         return False
# #     record = resp.data[0]
# #     otp_hash = hashlib.sha256(otp.encode()).hexdigest()
# #     return otp_hash == record.get("otp_hash")
# #
# # # ------------------ SUPABASE HELPERS ------------------
# # def get_user_by_email(email: str):
# #     try:
# #         resp = supabase.table("users").select("*").eq("email", email).limit(1).execute()
# #     except Exception:
# #         return None
# #     if resp.error or not resp.data:
# #         return None
# #     return resp.data[0]
# #
# # def create_user(email: str, username: str, password_hash: str):
# #     data = {
# #         "email": email,
# #         "username": username,
# #         "password_hash": password_hash,
# #         "is_verified": True,
# #         "created_at": datetime.utcnow().isoformat()
# #     }
# #     try:
# #         resp = supabase.table("users").insert(data).execute()
# #         return resp
# #     except Exception as e:
# #         st.error(f"Failed to create user in database: {e}")
# #         return None
# #
# # # ------------------ UI ------------------
# # st.set_page_config(page_title="Auth Demo with Supabase", layout="wide")
# # st.markdown(
# #     """
# # <style>
# # .top-right {position: fixed; top: 12px; right: 18px;}
# # </style>
# # """,
# #     unsafe_allow_html=True,
# # )
# #
# # # session state
# # if "user" not in st.session_state:
# #     st.session_state.user = None
# #
# # # Landing / Auth page
# # st.title("Welcome — Please log in")
# # col1, col2 = st.columns([1, 1])
# #
# # with col1:
# #     with st.form("login_form"):
# #         st.subheader("Login")
# #         login_email = st.text_input("Email").strip()
# #         login_password = st.text_input("Password", type="password")
# #         login_submit = st.form_submit_button("Login")
# #         if login_submit:
# #             if not login_email or not login_password:
# #                 st.error("Please provide both email and password.")
# #             else:
# #                 user = get_user_by_email(login_email)
# #                 if not user:
# #                     st.error("No account found with that email. Please sign up.")
# #                 else:
# #                     if not verify_password(login_password, user.get("password_hash", "")):
# #                         st.error("Invalid password.")
# #                     else:
# #                         st.session_state.user = {"email": user.get("email"), "username": user.get("username")}
# #                         st.success("Logged in successfully!")
# #                         st.experimental_rerun()
# #
# # with col2:
# #     with st.form("signup_form"):
# #         st.subheader("Sign up")
# #         signup_email = st.text_input("Email (to receive OTP)", key="su_email").strip()
# #         signup_username = st.text_input("Username", key="su_username").strip()
# #         signup_password = st.text_input("Password", type="password", key="su_password")
# #         signup_confirm = st.text_input("Confirm password", type="password", key="su_confirm")
# #         send_otp = st.form_submit_button("Send OTP & Create Account")
# #         if send_otp:
# #             # validations
# #             if not signup_email or not signup_username or not signup_password or not signup_confirm:
# #                 st.error("All fields are required.")
# #             elif signup_password != signup_confirm:
# #                 st.error("Passwords do not match.")
# #             elif len(signup_password) < 8:
# #                 st.error("Password must be at least 8 characters.")
# #             elif not is_valid_email(signup_email):
# #                 st.error("Please enter a valid email address.")
# #             elif get_user_by_email(signup_email):
# #                 st.error("An account with this email already exists. Please log in.")
# #             else:
# #                 # generate OTP, store hashed OTP, email OTP
# #                 otp = f"{random.randint(100000, 999999)}"
# #                 sent = send_otp_via_smtp(signup_email, otp)
# #                 if sent:
# #                     create_otp_for_email(signup_email, otp, expire_minutes=10)
# #                     st.success("OTP sent to your email. Please enter the OTP below to verify and complete signup.")
# #                     st.session_state.pending_signup = {
# #                         "email": signup_email,
# #                         "username": signup_username,
# #                         "password": signup_password
# #                     }
# #
# # # OTP verification area (only displayed if pending_signup exists)
# # if st.session_state.get("pending_signup"):
# #     st.markdown("---")
# #     st.subheader("Verify email with OTP to complete signup")
# #     otp_input = st.text_input("Enter OTP sent to your email", key="otp_input")
# #     verify_btn = st.button("Verify & Create Account")
# #     if verify_btn:
# #         pending = st.session_state.pending_signup
# #         if not otp_input:
# #             st.error("Please enter the OTP.")
# #         elif check_otp(pending["email"], otp_input):
# #             # create user
# #             hashed = hash_password(pending["password"])
# #             create_user(pending["email"], pending["username"], hashed)
# #             st.success("Account created successfully! Please login.")
# #             del st.session_state.pending_signup
# #             st.experimental_rerun()
# #         else:
# #             st.error("Invalid or expired OTP. Try signing up again.")
# #
# # # If logged in, show welcome page
# # if st.session_state.user:
# #     username = st.session_state.user.get("username")
# #     # top-right username + logout
# #     st.markdown(f"<div class='top-right'><b>{username}</b> — <a href='#' id='logout'>Logout</a></div>", unsafe_allow_html=True)
# #     st.subheader(f"Welcome, {username}!")
# #     if st.button("Logout"):
# #         st.session_state.user = None
# #         st.success("Logged out.")
# #         st.experimental_rerun()
#
# # streamlit_app.py
# import streamlit as st
# from supabase import create_client, Client
# from datetime import datetime, timedelta
# import os
# import re
# import smtplib
# import random
# import hashlib
# import bcrypt
# from dotenv import load_dotenv
#
# load_dotenv()
#
# # ------------------ CONFIG ------------------
# SUPABASE_URL = os.getenv("SUPABASE_URL", "")
# SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")  # service-role is required for server-side inserts (secure this)
# SMTP_HOST = os.getenv("SMTP_HOST", "")
# SMTP_PORT = int(os.getenv("SMTP_PORT", 587) or 587)
# SMTP_USER = os.getenv("SMTP_USER", "")
# SMTP_PASS = os.getenv("SMTP_PASS", "")
# FROM_EMAIL = os.getenv("FROM_EMAIL", SMTP_USER)
#
# if not SUPABASE_URL or not SUPABASE_KEY:
#     st.error("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set in environment variables.")
#     st.stop()
#
# # Create client
# try:
#     supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
# except Exception as e:
#     st.error(f"Failed to create Supabase client: {e}")
#     st.stop()
#
# # ------------------ UTILITIES ------------------
# EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
#
# def is_valid_email(email: str) -> bool:
#     return bool(EMAIL_REGEX.match(email))
#
# def hash_password(plain: str) -> str:
#     salt = bcrypt.gensalt()
#     return bcrypt.hashpw(plain.encode(), salt).decode()
#
# def verify_password(plain: str, hashed: str) -> bool:
#     try:
#         return bcrypt.checkpw(plain.encode(), hashed.encode())
#     except Exception:
#         return False
#
# def send_otp_via_smtp(recipient_email: str, otp: str) -> bool:
#     if not (SMTP_HOST and SMTP_USER and SMTP_PASS):
#         st.error("SMTP configuration is missing. Check SMTP_HOST, SMTP_USER, SMTP_PASS in your .env")
#         return False
#     try:
#         server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10)
#         server.starttls()
#         server.login(SMTP_USER, SMTP_PASS)
#         subject = "Your verification OTP"
#         body = f"Your verification OTP is: {otp}. It expires in 10 minutes."
#         msg = f"From: {FROM_EMAIL}\r\nTo: {recipient_email}\r\nSubject: {subject}\r\n\r\n{body}"
#         server.sendmail(FROM_EMAIL, [recipient_email], msg)
#         server.quit()
#         return True
#     except Exception as e:
#         st.error(f"Failed to send OTP: {e}")
#         return False
#
# # ------------------ SUPABASE HELPERS (robust to client response shape) ------------------
# def _resp_has_data(resp) -> bool:
#     """
#     Safely check if a supabase response has non-empty 'data'.
#     Different supabase client versions return different shapes; avoid attribute errors.
#     """
#     if resp is None:
#         return False
#     # Many responses expose .data; some expose ['data'] inside a dict-like object
#     data = None
#     try:
#         data = getattr(resp, "data", None)
#     except Exception:
#         data = None
#     if data is None:
#         # try dict-like access
#         try:
#             data = resp.get("data") if isinstance(resp, dict) else None
#         except Exception:
#             data = None
#     return bool(data)
#
# def get_user_by_email(email: str):
#     try:
#         resp = supabase.table("users").select("*").eq("email", email).limit(1).execute()
#     except Exception as e:
#         st.error(f"Database error while fetching user: {e}")
#         return None
#
#     # handle multiple response structures
#     data = getattr(resp, "data", None)
#     if data is None and isinstance(resp, dict):
#         data = resp.get("data")
#     if not data:
#         return None
#     # data is expected to be a list
#     if isinstance(data, list) and len(data) >= 1:
#         return data[0]
#     return None
#
# def create_user(email: str, username: str, password_hash: str):
#     data = {
#         "email": email,
#         "username": username,
#         "password_hash": password_hash,
#         "is_verified": True,
#         "created_at": datetime.utcnow().isoformat()
#     }
#     try:
#         resp = supabase.table("users").insert(data).execute()
#     except Exception as e:
#         st.error(f"Failed to create user in database: {e}")
#         return None
#
#     # check insert success
#     inserted = getattr(resp, "data", None) or (resp.get("data") if isinstance(resp, dict) else None)
#     if not inserted:
#         st.error("User creation returned no data. Check Supabase logs and RLS/policies.")
#         return None
#     return inserted
#
# def create_otp_for_email(email: str, otp: str, expire_minutes: int = 10):
#     expires_at = (datetime.utcnow() + timedelta(minutes=expire_minutes)).isoformat()
#     otp_hash = hashlib.sha256(otp.encode()).hexdigest()
#     payload = {
#         "email": email,
#         "otp_hash": otp_hash,
#         "expires_at": expires_at
#     }
#     try:
#         resp = supabase.table("email_otps").insert(payload).execute()
#     except Exception as e:
#         st.error(f"Failed to insert OTP record: {e}")
#         return False
#     # we don't strictly need the returned data here but check success
#     if not _resp_has_data(resp):
#         st.error("Failed to store OTP in database. Check Supabase logs and RLS/policies.")
#         return False
#     return True
#
# def check_otp(email: str, otp: str) -> bool:
#     now = datetime.utcnow().isoformat()
#     try:
#         # order syntax: many versions support order("created_at", desc=True)
#         resp = (
#             supabase.table("email_otps")
#             .select("*")
#             .eq("email", email)
#             .gt("expires_at", now)
#             .order("created_at", {"ascending": False})  # fallback shape
#             .limit(1)
#             .execute()
#         )
#     except Exception:
#         try:
#             # alternative order syntax
#             resp = (
#                 supabase.table("email_otps")
#                 .select("*")
#                 .eq("email", email)
#                 .gt("expires_at", now)
#                 .order("created_at", desc=True)
#                 .limit(1)
#                 .execute()
#             )
#         except Exception:
#             return False
#
#     data = getattr(resp, "data", None) or (resp.get("data") if isinstance(resp, dict) else None)
#     if not data:
#         return False
#     record = data[0]
#     otp_hash = hashlib.sha256(otp.encode()).hexdigest()
#     return otp_hash == record.get("otp_hash")
#
# # ------------------ UI ------------------
# st.set_page_config(page_title="Auth Demo with Supabase", layout="wide")
# st.markdown(
#     """
# <style>
# .top-right {position: fixed; top: 12px; right: 18px;}
# </style>
# """,
#     unsafe_allow_html=True,
# )
#
# # session state
# if "user" not in st.session_state:
#     st.session_state.user = None
#
# st.title("Welcome — Please log in")
# col1, col2 = st.columns([1, 1])
#
# with col1:
#     with st.form("login_form"):
#         st.subheader("Login")
#         login_email = st.text_input("Email").strip()
#         login_password = st.text_input("Password", type="password")
#         login_submit = st.form_submit_button("Login")
#         if login_submit:
#             if not login_email or not login_password:
#                 st.error("Please provide both email and password.")
#             else:
#                 user = get_user_by_email(login_email)
#                 if not user:
#                     st.error("No account found with that email. Please sign up.")
#                 else:
#                     if not verify_password(login_password, user.get("password_hash", "")):
#                         st.error("Invalid password.")
#                     else:
#                         st.session_state.user = {"email": user.get("email"), "username": user.get("username")}
#                         st.success("Logged in successfully!")
#                         st.experimental_rerun()
#
# with col2:
#     with st.form("signup_form"):
#         st.subheader("Sign up")
#         signup_email = st.text_input("Email (to receive OTP)", key="su_email").strip()
#         signup_username = st.text_input("Username", key="su_username").strip()
#         signup_password = st.text_input("Password", type="password", key="su_password")
#         signup_confirm = st.text_input("Confirm password", type="password", key="su_confirm")
#         send_otp = st.form_submit_button("Send OTP & Create Account")
#         if send_otp:
#             # validations
#             if not signup_email or not signup_username or not signup_password or not signup_confirm:
#                 st.error("All fields are required.")
#             elif signup_password != signup_confirm:
#                 st.error("Passwords do not match.")
#             elif len(signup_password) < 8:
#                 st.error("Password must be at least 8 characters.")
#             elif not is_valid_email(signup_email):
#                 st.error("Please enter a valid email address.")
#             elif get_user_by_email(signup_email):
#                 st.error("An account with this email already exists. Please log in.")
#             else:
#                 otp = f"{random.randint(100000, 999999)}"
#                 sent = send_otp_via_smtp(signup_email, otp)
#                 if sent:
#                     stored = create_otp_for_email(signup_email, otp, expire_minutes=10)
#                     if stored:
#                         st.success("OTP sent to your email. Please enter the OTP below to verify and complete signup.")
#                         st.session_state.pending_signup = {
#                             "email": signup_email,
#                             "username": signup_username,
#                             "password": signup_password
#                         }
#                     else:
#                         st.error("Failed to store OTP. Please try again or contact support.")
#
# # OTP verification area
# if st.session_state.get("pending_signup"):
#     st.markdown("---")
#     st.subheader("Verify email with OTP to complete signup")
#     otp_input = st.text_input("Enter OTP sent to your email", key="otp_input")
#     verify_btn = st.button("Verify & Create Account")
#     if verify_btn:
#         pending = st.session_state.pending_signup
#         if not otp_input:
#             st.error("Please enter the OTP.")
#         elif check_otp(pending["email"], otp_input):
#             hashed = hash_password(pending["password"])
#             created = create_user(pending["email"], pending["username"], hashed)
#             if created:
#                 st.success("Account created successfully! Please login.")
#                 del st.session_state.pending_signup
#                 st.experimental_rerun()
#             else:
#                 st.error("Account creation failed. Please try again.")
#         else:
#             st.error("Invalid or expired OTP. Try signing up again.")
#
# # If logged in, show welcome page
# if st.session_state.user:
#     username = st.session_state.user.get("username")
#     st.markdown(f"<div class='top-right'><b>{username}</b> — <a href='#' id='logout'>Logout</a></div>", unsafe_allow_html=True)
#     st.subheader(f"Welcome, {username}!")
#     if st.button("Logout"):
#         st.session_state.user = None
#         st.success("Logged out.")
#         st.experimental_rerun()


# streamlit_app.py (fixed safe rerun)
import streamlit as st
from supabase import create_client, Client
from datetime import datetime, timedelta
import os
import re
import smtplib
import random
import hashlib
import bcrypt
from dotenv import load_dotenv
import time

load_dotenv()

# ------------------ CONFIG ------------------
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")  # service-role is required for server-side inserts (secure this)
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587) or 587)
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", SMTP_USER)

# ------------------ Helpers ------------------
def safe_rerun():
    """
    Call Streamlit's experimental_rerun if available (some Streamlit versions don't have it).
    If not available, do nothing (avoid AttributeError). This keeps the app crash-free.
    """
    rerun_fn = getattr(st, "experimental_rerun", None)
    if callable(rerun_fn):
        try:
            rerun_fn()
            return
        except Exception:
            # If it fails for any reason, fall through to harmless behavior below
            pass
    # Fallback: set a flag to notify user to refresh if necessary (harmless)
    st.session_state._refresh_suggested = True

# ------------------ ENV CHECK ------------------
if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set in environment variables.")
    st.stop()

# Create supabase client
try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception as e:
    st.error(f"Failed to create Supabase client: {e}")
    st.stop()

# ------------------ UTILITIES ------------------
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def is_valid_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match(email))

def hash_password(plain: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(plain.encode(), salt).decode()

def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode(), hashed.encode())
    except Exception:
        return False

def send_otp_via_smtp(recipient_email: str, otp: str) -> bool:
    if not (SMTP_HOST and SMTP_USER and SMTP_PASS):
        st.error("SMTP configuration is missing. Check SMTP_HOST, SMTP_USER, SMTP_PASS in your .env")
        return False
    try:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        subject = "Your verification OTP"
        body = f"Your verification OTP is: {otp}. It expires in 10 minutes."
        msg = f"From: {FROM_EMAIL}\r\nTo: {recipient_email}\r\nSubject: {subject}\r\n\r\n{body}"
        server.sendmail(FROM_EMAIL, [recipient_email], msg)
        server.quit()
        return True
    except Exception as e:
        st.error(f"Failed to send OTP: {e}")
        return False

# ------------------ SUPABASE HELPERS ------------------
def _resp_has_data(resp) -> bool:
    if resp is None:
        return False
    data = getattr(resp, "data", None)
    if data is None and isinstance(resp, dict):
        data = resp.get("data")
    return bool(data)

def get_user_by_email(email: str):
    try:
        resp = supabase.table("users").select("*").eq("email", email).limit(1).execute()
    except Exception as e:
        st.error(f"Database error while fetching user: {e}")
        return None

    data = getattr(resp, "data", None)
    if data is None and isinstance(resp, dict):
        data = resp.get("data")
    if not data:
        return None
    if isinstance(data, list) and len(data) >= 1:
        return data[0]
    return None

def create_user(email: str, username: str, password_hash: str):
    data = {
        "email": email,
        "username": username,
        "password_hash": password_hash,
        "is_verified": True,
        "created_at": datetime.utcnow().isoformat()
    }
    try:
        resp = supabase.table("users").insert(data).execute()
    except Exception as e:
        st.error(f"Failed to create user in database: {e}")
        return None

    inserted = getattr(resp, "data", None) or (resp.get("data") if isinstance(resp, dict) else None)
    if not inserted:
        st.error("User creation returned no data. Check Supabase logs and RLS/policies.")
        return None
    return inserted

def create_otp_for_email(email: str, otp: str, expire_minutes: int = 10):
    expires_at = (datetime.utcnow() + timedelta(minutes=expire_minutes)).isoformat()
    otp_hash = hashlib.sha256(otp.encode()).hexdigest()
    payload = {
        "email": email,
        "otp_hash": otp_hash,
        "expires_at": expires_at
    }
    try:
        resp = supabase.table("email_otps").insert(payload).execute()
    except Exception as e:
        st.error(f"Failed to insert OTP record: {e}")
        return False
    if not _resp_has_data(resp):
        st.error("Failed to store OTP in database. Check Supabase logs and RLS/policies.")
        return False
    return True

def check_otp(email: str, otp: str) -> bool:
    now = datetime.utcnow().isoformat()
    try:
        resp = (
            supabase.table("email_otps")
            .select("*")
            .eq("email", email)
            .gt("expires_at", now)
            .order("created_at", {"ascending": False})
            .limit(1)
            .execute()
        )
    except Exception:
        try:
            resp = (
                supabase.table("email_otps")
                .select("*")
                .eq("email", email)
                .gt("expires_at", now)
                .order("created_at", desc=True)
                .limit(1)
                .execute()
            )
        except Exception:
            return False

    data = getattr(resp, "data", None) or (resp.get("data") if isinstance(resp, dict) else None)
    if not data:
        return False
    record = data[0]
    otp_hash = hashlib.sha256(otp.encode()).hexdigest()
    return otp_hash == record.get("otp_hash")

# ------------------ UI ------------------
st.set_page_config(page_title="Auth Demo with Supabase", layout="wide")
st.markdown(
    """
<style>
.top-right {position: fixed; top: 12px; right: 18px;}
</style>
""",
    unsafe_allow_html=True,
)

# session state
if "user" not in st.session_state:
    st.session_state.user = None

# show refresh suggestion message if set by safe_rerun
if st.session_state.get("_refresh_suggested"):
    st.info("If parts of the page don't update automatically, please refresh your browser (F5).")
    # clear the flag so message is shown only once
    st.session_state._refresh_suggested = False

st.title("Welcome — Please log in")
col1, col2 = st.columns([1, 1])

with col1:
    with st.form("login_form"):
        st.subheader("Login")
        login_email = st.text_input("Email").strip()
        login_password = st.text_input("Password", type="password")
        login_submit = st.form_submit_button("Login")
        if login_submit:
            if not login_email or not login_password:
                st.error("Please provide both email and password.")
            else:
                user = get_user_by_email(login_email)
                if not user:
                    st.error("No account found with that email. Please sign up.")
                else:
                    if not verify_password(login_password, user.get("password_hash", "")):
                        st.error("Invalid password.")
                    else:
                        st.session_state.user = {"email": user.get("email"), "username": user.get("username")}
                        st.success("Logged in successfully!")
                        # try rerun safely
                        safe_rerun()

with col2:
    with st.form("signup_form"):
        st.subheader("Sign up")
        signup_email = st.text_input("Email (to receive OTP)", key="su_email").strip()
        signup_username = st.text_input("Username", key="su_username").strip()
        signup_password = st.text_input("Password", type="password", key="su_password")
        signup_confirm = st.text_input("Confirm password", type="password", key="su_confirm")
        send_otp = st.form_submit_button("Send OTP & Create Account")
        if send_otp:
            # validations
            if not signup_email or not signup_username or not signup_password or not signup_confirm:
                st.error("All fields are required.")
            elif signup_password != signup_confirm:
                st.error("Passwords do not match.")
            elif len(signup_password) < 8:
                st.error("Password must be at least 8 characters.")
            elif not is_valid_email(signup_email):
                st.error("Please enter a valid email address.")
            elif get_user_by_email(signup_email):
                st.error("An account with this email already exists. Please log in.")
            else:
                otp = f"{random.randint(100000, 999999)}"
                sent = send_otp_via_smtp(signup_email, otp)
                if sent:
                    stored = create_otp_for_email(signup_email, otp, expire_minutes=10)
                    if stored:
                        st.success("OTP sent to your email. Please enter the OTP below to verify and complete signup.")
                        st.session_state.pending_signup = {
                            "email": signup_email,
                            "username": signup_username,
                            "password": signup_password
                        }
                    else:
                        st.error("Failed to store OTP. Please try again or contact support.")

# OTP verification area
if st.session_state.get("pending_signup"):
    st.markdown("---")
    st.subheader("Verify email with OTP to complete signup")
    otp_input = st.text_input("Enter OTP sent to your email", key="otp_input")
    verify_btn = st.button("Verify & Create Account")
    if verify_btn:
        pending = st.session_state.pending_signup
        if not otp_input:
            st.error("Please enter the OTP.")
        elif check_otp(pending["email"], otp_input):
            hashed = hash_password(pending["password"])
            created = create_user(pending["email"], pending["username"], hashed)
            if created:
                st.success("Account created successfully! Please login.")
                # remove pending signup so form resets
                del st.session_state.pending_signup
                # try to refresh safely
                safe_rerun()
            else:
                st.error("Account creation failed. Please try again.")
        else:
            st.error("Invalid or expired OTP. Try signing up again.")

# If logged in, show welcome page
if st.session_state.user:
    username = st.session_state.user.get("username")
    st.markdown(f"<div class='top-right'><b>{username}</b> — <a href='#' id='logout'>Logout</a></div>", unsafe_allow_html=True)
    st.subheader(f"Welcome, {username}!")
    if st.button("Logout"):
        st.session_state.user = None
        st.success("Logged out.")
        safe_rerun()
