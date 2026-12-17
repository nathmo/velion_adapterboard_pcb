# Datasheets

Datasheets and drawings of the connectors on the two adapter boards. File names are `<maker>_<part>_...pdf`;
the Higo drawings keep the names Higo / A&C sent them under.

| File | Part | Refs | Source |
|---|---|---|---|
| Z209BM C 04 00 0000_F02FTA177-B000_X1.pdf | Higo Z209BM panel, Mini B 2-pin, red housing. Drawing gives no contact positions | J218-J221 | Higo via A&C (email 2026-12-17) |
| Z309BM C 04 00 0000_F03FTA149-B000_X1.pdf | Higo Z309BM panel, Mini B 3-pin, yellow housing | J216, J217 | Higo via A&C |
| Z409BM C 04 00 0000_F04FTA088-00_X1.pdf | Higo Z409BM panel, Mini B 4-pin, blue housing | J213 | Higo via A&C |
| Z509BM C 04 00 0000_F05FTA222-B000_X1.pdf | Higo Z509BM panel, Mini B 5-pin, green housing | J212 | Higo via A&C |
| Z609BM C 04 00 0000.pdf | Higo Z609BM panel, Mini B 6-pin, purple housing | J214, J215 | Higo via A&C |
| Higo_Z209BM..Z609BM_contact-positions_redline.pdf | Higo drawings with contact positions added in blue by scaling (PCD 4.00, 60 deg pitch), for confirmation by Higo | J212-J221 | own (copied from velion_mainboard_pcb) |
| Higo_Z209BM-Z609BM_contact-positions.pdf | All five Mini B contact layouts on one page, made by `scripts/higo_contact_positions.py` | J212-J221 | own |
| Higo_Z209-609BM_3D_preview.png | Render of the Mini B STEP models (`scripts/higo_step_model.py`) | | own |
| Higo_Z809FM_C_04_00_0000_product-sheet.pdf | Higo Z809FM C 04 00 0000, Mini F 8-pin female panel connector, straight PCB contacts, 2 A, 60 V DC, IP67 (web product sheet; no contact positions) | J211 | higoconnector.com |
| Higo_Z809FM_contact-positions_redline.pdf | Product sheet with a blue note and an added page 2: contact layout measured on the drawing (1.60 grid, contact 8 on the centre), X/Y table, questions Q1-Q4 for Higo. Made by `scripts/higo_z809fm_redline.py` | J211 | own |
| JST_JWPF_B0xB-JWPF-SK-R.pdf | JST JWPF 2.0 mm waterproof connector family (IPX7, 3 A, 100 V): headers B02B/B03B/B04B/B06B/B08B-JWPF-SK-R, housings 02R..08R-JWPF-VSLE, contact SWPR-001T-P025 | J111-J120 | LCSC (JST eJWPF) |

The 2x25 2.54 mm socket (J101, J201) and the M3 mounting holes are generic and have no sheet here.
