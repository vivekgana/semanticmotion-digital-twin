# Hardware cart and supplier order notes

The Gradio app's **Hardware shopping cart** tab starts with a six-item,
single-joint prototype cart. Quantities can be changed; additional line items
can be added or removed; the app calculates line totals, the cart subtotal, a
$40 reserve for bench wiring/fuses/fixture materials, and budget headroom.
"Prepare supplier orders" groups items by retailer and provides product links.
The cart is session-scoped and reloads the starter BOM in a new session; it does
not persist a purchase cart across browser sessions or Space restarts.

## Default single-joint cart

| Item | Qty | Supplier | Listed unit price | Line total |
|---|---:|---|---:|---:|
| DFRobot ST3215 12V serial-bus servo, SKU SER0070 | 1 | DFRobot | $19.90 | $19.90 |
| DFRobot serial-bus servo driver, SKU DRI0057 | 1 | DFRobot | $5.00 | $5.00 |
| ESP32-S3 DevKit N16R8-M | 1 | Geekworm | $16.00 | $16.00 |
| AutomationDirect PSA-12-75, 12V / 6.2A | 1 | AutomationDirect | $26.00 | $26.00 |
| Latching E-stop switch, NC auxiliary contact | 1 | Abra Electronics | $12.08 | $12.08 |
| ATO 30A DC contactor (select 12V coil) | 1 | ATO | $87.23 | $87.23 |
| **Hardware subtotal** | | | | **$166.21** |
| Bench wire / fuse / bracket reserve | | | | **$40.00** |
| **Projected before tax and shipping** | | | | **$206.21** |

Listings and availability can change. The $40 reserve is not a quoted item or
retailer cart line; use it for a correctly sized fused distribution block,
cable/ferrules, mounting plate, mechanical stop and guard. Actual tax, shipping,
duties and final stock are calculated by each seller at checkout.

## Supplier links and technical checks

- [DFRobot ST3215 12V servo — $19.90 listed](https://www.dfrobot.com/product-2962.html).
  Published specifications include 12V rated working voltage, 2.7A stall
  current, 10 kg·cm rated load, 30 kg·cm stall torque, 1:345 gear ratio,
  360-degree encoder feedback and half-duplex TTL UART. Stall torque is not a
  continuous payload rating.
- [DFRobot DRI0057 serial-bus driver — $5.00 listed](https://www.dfrobot.com/product-3002.html).
  The product page says it controls ST/SC series bus servos, up to 253 devices,
  with USB/UART and 9–12.6V input. Confirm the exact host UART pins, electrical
  levels and bus direction handling before connecting the ESP32.
- [Geekworm ESP32-S3 DevKit N16R8-M — $16.00 catalog listing](https://geekworm.com/products/esp32-s3-dev-kit-n16r8-m).
- [AutomationDirect PSA-12-75 — $26.00 listed](https://www.automationdirect.com/adc/shopping/catalog/power_products_%28electrical%29/dc_power_supplies/din_rail_mount/psa-12-75).
  12V / 6.2A is for one servo on the prototype bench only.
- [Abra latching E-stop switch — $12.08 listed](https://abra-electronics.com/electromechanical/switches/emergency-switches/emergency-stop-push-button-switch-w-led-12v.html).
  Its NC auxiliary contact belongs in the contactor coil loop. Do not rely on
  the pushbutton's stated contact rating to interrupt the servo power bus.
- [ATO DC contactor listings — $87.23 starting configuration](https://www.ato.com/dc-contactors?viewmode=grid).
  Select the 12V-coil model and verify the manufacturer's DC interrupt rating,
  current derating and terminals before purchase. It is not a safety-rated
  system by itself.

## Order process

1. Review the line items and quantity in the SemanticMotion cart.
2. Click each linked product and confirm the exact SKU, voltage, stock and
   delivery availability.
3. Buy from each retailer separately; the cart does not consolidate payment
   across vendors.
4. Confirm shipping, tax, and the final total on each retailer checkout page.
5. Save the order confirmations and receipts to the project build record.

No supplier order is submitted by the app. The cart is a procurement worksheet
and link pack; it does not store payment details or shipping addresses. GatePay
Merchant MCP is not a consumer checkout API and is not used for retail payments.

## Six-axis expansion after the bench test

The catalog also includes an optional [AutomationDirect PSA-12-240 12V / 20A
supply](https://www.automationdirect.com/adc/shopping/catalog/power_products_%28electrical%29/dc_power_supplies/din_rail_mount/psa-12-240)
at $60.00. It is not preloaded in the cart. Add five more ST3215 units by
increasing the servo quantity from one to six, and remove the PSA-12-75 6.2A
bench supply before adding the PSA-12-240 upgrade.

Do not order five additional servos yet. First validate one servo, its horn and
bearing mount, the DRI0057 board, UART communications, E-stop power cut, current
draw and thermal behavior. After that, size the six-axis power distribution:
six DFRobot ST3215 units at the current listed price would be $119.40 before
driver/controller, arm frame, safety hardware, wiring, tax and shipping. Six
servos at 2.7A stall each imply 16.2A theoretical combined stall current; the
prototype 6.2A supply is not suitable for six axes. A 12V/20A supply is a
planning candidate only after measured simultaneous load and derating review.
