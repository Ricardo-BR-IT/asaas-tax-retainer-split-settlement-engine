# Asaas Tax-Retainer & Split-Settlement Engine (ASAAS)

Automates the calculation and withholding of federal taxes (ISS, IRRF, CSLL, PIS, COFINS) on split-payment settlements, ensuring net-payouts are compliant with Brazilian tax law before funds hit the sub-account.

- **Live Cloud Console & OAuth Install:** https://www.cronorio.com.br/platform-hub/apps/asaas/asaas-tax-retainer-split-settlement-engine
- **REST Execution Endpoint:** `https://www.cronorio.com.br/platform-hub/api/asaas/asaas-tax-retainer-split-settlement-engine/execute`
- **Webhook Receiver:** `https://www.cronorio.com.br/platform-hub/webhooks/asaas/asaas-tax-retainer-split-settlement-engine`
- **Commercial License (Stripe / PIX):** https://www.cronorio.com.br/venture-studio/apps/asaas-tax-retainer-split-settlement-engine/checkout.php?plan=Pro&amount=79

## Run Tests Locally
```bash
pytest test_handler.py -v
```
