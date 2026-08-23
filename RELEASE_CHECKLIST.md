# Home Assistant Connector — Release Checklist

## Release target

- Repository: pending public GitHub creation
- Branch: `main`
- Extension ID: `home-assistant-connector`
- Version: `0.1.0`

## Verified locally

- `python -m py_compile *.py`: passed.
- `python -m unittest -v test_home_assistant_client.py`: 5 tests passed.
- `import main`: passed.
- `imperal build .`: passed.
- `imperal validate .`: 0 errors and 0 warnings.
- Function registration/pricing consistency: 25 functions and 25 price records.
- Capability boundary checks cover HTTPS/private HTTP controls, unsafe paths, absent tokens and normalized HTTP failures.

## Required release sequence

1. Create a public GitHub repository and push the reviewed source on `main`.
2. Verify no token or local virtual environment is tracked.
3. Register the Marketplace app using the public Git URL.
4. Deploy the pushed `main` revision to Imperal.
5. Apply and verify the committed per-action pricing.
6. Submit the deployed app for Marketplace review.

No Imperal deployment or review submission may precede the public Git push.
