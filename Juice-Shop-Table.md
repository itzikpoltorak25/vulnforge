| #   | Name                                       | Method | Authentication required | What it does                                        |
| --- | ------------------------------------------ | ------ | ----------------------- | --------------------------------------------------- |
| 1   | `/api/Addresss`                            | GET    | Y                       | Lists the user's delivery addresses                 |
| 2   | `/api/Addresss`                            | POST   | Y                       | Creates a new delivery address                      |
| 3   | `/api/Addresss/{id}`                       | DELETE | Y                       | Deletes a delivery address                          |
| 4   | `/api/Addresss/{id}`                       | GET    | Y                       | Returns one delivery address by id                  |
| 5   | `/api/Addresss/{id}`                       | PUT    | Y                       | Updates a delivery address                          |
| 6   | `/api/BasketItems`                         | POST   | Y                       | Adds a product to the basket                        |
| 7   | `/api/BasketItems/{id}`                    | DELETE | Y                       | Removes an item from the basket                     |
| 8   | `/api/BasketItems/{id}`                    | GET    | Y                       | Returns one basket item by id                       |
| 9   | `/api/BasketItems/{id}`                    | PUT    | Y                       | Changes the quantity of a basket item               |
| 10  | `/api/Cards`                               | GET    | Y                       | Lists the user's saved payment cards                |
| 11  | `/api/Cards`                               | POST   | Y                       | Saves a new payment card                            |
| 12  | `/api/Cards/{id}`                          | DELETE | Y                       | Deletes a payment card                              |
| 13  | `/api/Cards/{id}`                          | GET    | Y                       | Returns one payment card by id                      |
| 14  | `/api/Challenges`                          | GET    | N                       | Lists the challenge set                             |
| 15  | `/api/Complaints`                          | POST   | Y                       | Files a customer complaint                          |
| 16  | `/api/Deliverys`                           | GET    | N                       | Lists the available delivery methods                |
| 17  | `/api/Deliverys/{id}`                      | GET    | N                       | Returns one delivery method by id                   |
| 18  | `/api/Feedbacks`                           | GET    | N                       | Lists submitted product feedback                    |
| 19  | `/api/Feedbacks`                           | POST   | N                       | Submits new product feedback                        |
| 20  | `/api/Feedbacks/{id}`                      | DELETE | Y                       | Deletes a feedback entry                            |
| 21  | `/api/Hints`                               | GET    | N                       | Lists the hints shown in the score board            |
| 22  | `/api/Hints/{id}`                          | PUT    | Y                       | Marks a hint as unlocked                            |
| 23  | `/api/Products`                            | GET    | N                       | Lists all products                                  |
| 24  | `/api/Products/{id}`                       | GET    | N                       | Returns one product by id                           |
| 25  | `/api/Products/{id}`                       | PUT    | Y                       | Updates a product                                   |
| 26  | `/api/Quantitys`                           | GET    | N                       | Lists stock quantities for products                 |
| 27  | `/api/Quantitys/{id}`                      | PUT    | Y                       | Updates the stock quantity of a product             |
| 28  | `/api/Recycles`                            | GET    | Y                       | Lists the user's recycling requests                 |
| 29  | `/api/Recycles`                            | POST   | Y                       | Creates a recycling request                         |
| 30  | `/api/SecurityAnswers`                     | POST   | N                       | Stores the answer to a security question            |
| 31  | `/api/SecurityQuestions`                   | GET    | N                       | Lists the available security questions              |
| 32  | `/api/Users`                               | GET    | Y                       | Lists user accounts                                 |
| 33  | `/api/Users`                               | POST   | N                       | Registers a new user account                        |
| 34  | `/api/Users/{id}`                          | GET    | N                       | Returns one user by id                              |
| 35  | `/ftp`                                     | GET    | N                       | Directory listing of the hidden file share          |
| 36  | `/promotion`                               | GET    | N                       | Promotional page                                    |
| 37  | `/rest/2fa/disable`                        | POST   | Y                       | Disables two-factor authentication                  |
| 38  | `/rest/2fa/setup`                          | POST   | Y                       | Sets up TOTP two-factor authentication              |
| 39  | `/rest/2fa/status`                         | GET    | Y                       | Returns the user's two-factor authentication status |
| 40  | `/rest/2fa/verify`                         | POST   | Y                       | Verifies a two-factor authentication code           |
| 41  | `/rest/admin/application-configuration`    | GET    | N                       | Returns the application configuration               |
| 42  | `/rest/admin/application-version`          | GET    | N                       | Returns the application version                     |
| 43  | `/rest/basket/{id}`                        | GET    | Y                       | Returns a basket by id                              |
| 44  | `/rest/basket/{id}/checkout`               | POST   | Y                       | Places an order for the basket                      |
| 45  | `/rest/basket/{id}/coupon/{coupon}`        | PUT    | Y                       | Applies a coupon to the basket                      |
| 46  | `/rest/captcha`                            | GET    | N                       | Issues a text captcha challenge                     |
| 47  | `/rest/chat`                               | POST   | N                       | Sends a chatbot message (streaming response)        |
| 48  | `/rest/continue-code`                      | GET    | Y                       | Returns a continue code for the user's progress     |
| 49  | `/rest/continue-code-findIt`               | GET    | Y                       | Returns a find-it continue code                     |
| 50  | `/rest/continue-code-findIt/apply`         | PUT    | Y                       | Restores find-it progress from a continue code      |
| 51  | `/rest/continue-code-fixIt`                | GET    | Y                       | Returns a fix-it continue code                      |
| 52  | `/rest/continue-code-fixIt/apply`          | PUT    | Y                       | Restores fix-it progress from a continue code       |
| 53  | `/rest/continue-code/apply`                | PUT    | Y                       | Restores progress from a continue code              |
| 54  | `/rest/country-mapping`                    | GET    | N                       | Maps countries to delivery price tiers              |
| 55  | `/rest/deluxe-membership`                  | GET    | Y                       | Returns the user's deluxe membership status         |
| 56  | `/rest/deluxe-membership`                  | POST   | Y                       | Upgrades the user to deluxe membership              |
| 57  | `/rest/image-captcha`                      | GET    | N                       | Issues an image captcha challenge                   |
| 58  | `/rest/languages`                          | GET    | N                       | Lists the available UI languages                    |
| 59  | `/rest/memories`                           | GET    | N                       | Lists shared photo memories                         |
| 60  | `/rest/memories`                           | POST   | Y                       | Uploads a photo memory                              |
| 61  | `/rest/order-history`                      | GET    | Y                       | Lists the user's past orders                        |
| 62  | `/rest/order-history/orders`               | GET    | Y                       | Lists the user's orders                             |
| 63  | `/rest/order-history/{id}/delivery-status` | PUT    | Y                       | Updates the delivery status of an order             |
| 64  | `/rest/passkey/credentials`                | GET    | Y                       | Lists the user's registered passkeys                |
| 65  | `/rest/passkey/credentials/{id}`           | DELETE | Y                       | Removes a registered passkey                        |
| 66  | `/rest/passkey/login-options`              | POST   | Y                       | Returns WebAuthn login options                      |
| 67  | `/rest/passkey/login-verify`               | POST   | Y                       | Verifies a WebAuthn login assertion                 |
| 68  | `/rest/passkey/register-options`           | GET    | Y                       | Returns WebAuthn registration options               |
| 69  | `/rest/passkey/register-verify`            | POST   | Y                       | Verifies a WebAuthn registration                    |
| 70  | `/rest/products/reviews`                   | PATCH  | Y                       | Partially updates a review                          |
| 71  | `/rest/products/reviews`                   | POST   | Y                       | Creates a review for a product                      |
| 72  | `/rest/products/search`                    | GET    | N                       | Searches products by query                          |
| 73  | `/rest/products/{id}/reviews`              | GET    | N                       | Lists the reviews for a product                     |
| 74  | `/rest/products/{id}/reviews`              | PUT    | Y                       | Creates or updates the user's review for a product  |
| 75  | `/rest/repeat-notification`                | GET    | N                       | Returns the repeat-notification state               |
| 76  | `/rest/saveLoginIp`                        | GET    | Y                       | Records the IP of the current login                 |
| 77  | `/rest/tags`                               | GET    | N                       | Lists product tags                                  |
| 78  | `/rest/track-order/{id}`                   | GET    | N                       | Returns the status of an order by tracking id       |
| 79  | `/rest/user/authentication-details`        | GET    | Y                       | Returns the user's authentication details           |
| 80  | `/rest/user/change-password`               | GET    | Y                       | Changes the password via query parameters           |
| 81  | `/rest/user/data-export`                   | POST   | Y                       | Exports the authenticated user's data               |
| 82  | `/rest/user/erasure-request`               | POST   | Y                       | Submits a GDPR erasure request                      |
| 83  | `/rest/user/login`                         | POST   | N                       | Authenticates a user and returns a JWT              |
| 84  | `/rest/user/reset-password`                | POST   | N                       | Resets a password using the security answer         |
| 85  | `/rest/user/security-question`             | GET    | N                       | Returns the security question for an email          |
| 86  | `/rest/user/whoami`                        | GET    | Y                       | Returns the authenticated user's identity           |
| 87  | `/rest/wallet/balance`                     | GET    | Y                       | Returns the user's wallet balance                   |
| 88  | `/rest/wallet/balance`                     | PUT    | Y                       | Adds funds to the user's wallet                     |
| 89  | `/rest/web3`                               | GET    | N                       | Returns the Web3 wallet integration state           |
| 90  | `/rest/web3/nftMintListen`                 | GET    | N                       | Waits for an incoming NFT mint event                |
| 91  | `/rest/web3/nftUnlocked`                   | GET    | N                       | Returns whether the NFT challenge is unlocked       |
| 92  | `/robots.txt`                              | GET    | N                       | Robots policy; points crawlers at /ftp              |
| 93  | `/security.txt`                            | GET    | N                       | Security contact policy                             |
