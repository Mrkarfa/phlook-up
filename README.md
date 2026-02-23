# 📱 Phone Number Lookup Tool (Truecaller-like)

A Python CLI application that looks up information about **Indian mobile numbers** — similar to Truecaller.

## ✨ Features

| Feature | Source |
|---------|--------|
| 🌍 Country detection | `phonenumbers` |
| 📡 Carrier / Operator | `phonenumbers` |
| 📍 SIM location | `phonenumbers` (geocoder) |
| 🕐 Timezone | `phonenumbers` |
| 👤 Registered name | Truecaller API (optional) |

## 🚀 Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

**Interactive mode** (recommended):

```bash
python main.py
```

**Direct lookup** from command line:

```bash
python main.py +919876543210
python main.py 9876543210
```

### 3. (Optional) Set up Truecaller for name lookup

To also see the **registered name**, you need a Truecaller auth token:

```bash
# Install truecallerpy globally
npm install -g truecallerpy

# Login with your phone number
truecallerpy --login -n <your_phone_number>

# Follow the OTP verification steps
```

The app will automatically detect the saved token.

## 📋 Example Output

```
╭──────────────────── 📋 Lookup Result ────────────────────╮
│  Field                 │ Details                          │
│────────────────────────│──────────────────────────────────│
│  📞  Number            │ +91 98765 43210                  │
│  🌍  Country           │ India  (+91)                     │
│  👤  Registered Name   │ N/A                              │
│  📡  Carrier / Operator│ Airtel                           │
│  📍  Location (SIM)    │ Delhi                            │
│  🕐  Timezone          │ Asia/Kolkata                     │
╰──────────────────────────────────────────────────────────╯
```

## 📦 Dependencies

- **phonenumbers** — Google's libphonenumber (Python port)
- **truecallerpy** — Truecaller API wrapper (optional, for name lookup)
- **rich** — Beautiful terminal formatting

## 📝 Supported Input Formats

| Format | Example |
|--------|---------|
| With country code | `+919876543210` |
| Without + prefix | `919876543210` |
| With leading 0 | `09876543210` |
| Just the number | `9876543210` |
| With spaces/dashes | `+91 98765-43210` |

## ⚠️ Notes

- This tool only supports **Indian mobile numbers** (+91).
- The **Registered Name** feature requires Truecaller authentication.
- Carrier and location data comes from Google's libphonenumber metadata database.
