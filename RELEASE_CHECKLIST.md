# Home Assistant Connector — Release Checklist

## Release target

- Repository: https://github.com/ivanco-bluebeeweb-com/home-assistant-connector
- Branch: `main`
- Extension ID: `home-assistant-connector`
- Version: `0.1.0`
- Public source SHA: `a5158580119ffb881ddbc9fa64e6bd0ea6013401`

## Verified locally

- `python -m py_compile *.py`: passed.
- `python -m unittest -v test_home_assistant_client.py`: 5 tests passed.
- `import main`: passed.
- `imperal build .`: passed.
- `imperal validate .`: 0 errors and 0 warnings.
- Function registration/pricing consistency: 25 functions and 25 price records.
- Capability boundary checks cover HTTPS/private HTTP controls, unsafe paths, absent tokens and normalized HTTP failures.
- Local and public `main` branch SHA were verified identical.

## Required Imperal sequence

1. Register the Marketplace app using the GitHub repository URL above.
2. Deploy the pushed `main` revision to Imperal.
3. Apply and verify the committed per-action pricing.
4. Submit the deployed app for Marketplace review.
