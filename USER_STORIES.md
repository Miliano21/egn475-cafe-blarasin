# User stories

1. **[MUST]** As a lunch customer, I want to see menu prices and availability, so that I can choose what to order.
  - Given a sandwich is available, when I open the menu page, then I see the sandwich name, price, and an option to add it.
   - Given a menu item is sold out, when I open the menu page, then I see “Sold out” next to the item and cannot add it.

2. **[MUST]** As a kitchen staff member, I want to move an order to the next status, so that customers know when their food is ready.
 - Given the order follows Received → Preparing → Ready → Picked Up and is currently Preparing, when I mark it Ready, then both the kitchen board and the customer status page show “Ready.”
   - Given an order is Received, when I try to mark it Picked Up, then the change is blocked and the order stays Received.
3. **[MUST]** As a lunch customer, I want to adjust quantities in my cart, so that I can check my order total before submitting.
  - Given my cart contains one $6 item, when I change its quantity to two, then the item subtotal shows $12.
  - Given my cart contains one item, when I remove the item, then I see an empty-cart message and cannot proceed to checkout.

4. **[MUST]** As a lunch customer, I want to submit a pickup order, so that the kitchen can start preparing my lunch before I arrive.
  - Given my cart contains available items, when I submit my pickup order, then I see an order number and a message that payment is due at pickup.
   - Given a staff member marked an item sold out after I added it to my cart but before I submitted my order, when I submit the order, then I see which item is sold out and no order is created.

5. **[MUST]** As a lunch customer, I want to check my pickup order status, so that I know when my lunch is ready to collect.
  - Given my order is marked Ready, when I look up my order number, then the page shows “Ready”.
  - Given my order number does not match any order, when I search using that number, then I see “Order not found” and no order details.

6. **[MUST]** As a kitchen staff member, I want to see active orders, so that I know what to prepare next.
  - Given the café has orders in Received, Preparing, Ready, and Picked Up, when I open the kitchen board, then I see the Received, Preparing, and Ready orders in submission order with their item quantities.
   - Given every order is marked Picked Up, when I open the kitchen board, then I see “No active orders.”

7. **[SHOULD]** As a kitchen staff member, I want to see completed orders, so that I can confirm which meals have been handed off.
 - Given two orders were marked Picked Up on different days during the prototype’s use, when I open order history, then I see both orders with their order numbers and items.
  - Given an order is Ready and still awaiting pickup, when I open order history, then that order is absent from the completed list.

8. **[SHOULD]** As a kitchen staff member, I want to mark an item sold out, so that customers can see what is available before they order.
  - Given a menu item is available, when I mark it sold out in Menu Management as a kitchen staff member, then the customer menu labels it “Sold out” and customers cannot add it.
   - Given I am using the customer view, when I open the menu, then I see no controls for changing item availability.