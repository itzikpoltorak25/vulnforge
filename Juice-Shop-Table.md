| #   | Target          | Path                                           | Method | Requires login | What it does                                                |
| --- | --------------- | ---------------------------------------------- | ------ | -------------- | ----------------------------------------------------------- |
| 1   | `10.0.2.2:3000` | `/`                                            | GET    | N              | SPA shell; serves the Angular application                   |
| 2   | `10.0.2.2:3000` | `/.well-known/security.txt`                    | GET    | N              | Security contact policy, well-known location                |
| 3   | `10.0.2.2:3000` | `/2fa/enter`                                   | GET    | N              | Two-factor code entry (SPA route)                           |
| 4   | `10.0.2.2:3000` | `/about`                                       | GET    | N              | About page (SPA route)                                      |
| 5   | `10.0.2.2:3000` | `/accounting`                                  | GET    | N              | Accounting page (SPA route)                                 |
| 6   | `10.0.2.2:3000` | `/address/create`                              | GET    | N              | New-address form (SPA route)                                |
| 7   | `10.0.2.2:3000` | `/address/edit`                                | GET    | N              | Edit-address form (SPA route)                               |
| 8   | `10.0.2.2:3000` | `/address/saved`                               | GET    | N              | Saved addresses page (SPA route)                            |
| 9   | `10.0.2.2:3000` | `/address/select`                              | GET    | N              | Address picker (SPA route)                                  |
| 10  | `10.0.2.2:3000` | `/api/Addresss`                                | GET    | Y              | Lists the user's addresses                                  |
| 11  | `10.0.2.2:3000` | `/api/Addresss`                                | POST   | Y              | Creates a delivery address                                  |
| 12  | `10.0.2.2:3000` | `/api/Addresss/{id}`                           | GET    | Y              | Returns one address by id                                   |
| 13  | `10.0.2.2:3000` | `/api/BasketItems`                             | POST   | Y              | Adds a product to a basket                                  |
| 14  | `10.0.2.2:3000` | `/api/BasketItems/{id}`                        | DELETE | Y              | Removes an item from the basket                             |
| 15  | `10.0.2.2:3000` | `/api/Cards`                                   | GET    | Y              | Lists saved payment cards                                   |
| 16  | `10.0.2.2:3000` | `/api/Cards`                                   | POST   | Y              | Saves a payment card                                        |
| 17  | `10.0.2.2:3000` | `/api/Cards/{id}`                              | GET    | Y              | Returns one card by id                                      |
| 18  | `10.0.2.2:3000` | `/api/Challenges`                              | GET    | N              | Lists challenges, filterable by name                        |
| 19  | `10.0.2.2:3000` | `/api/Challenges`                              | PUT    | N              | Updates challenge progress                                  |
| 20  | `10.0.2.2:3000` | `/api/Complaints`                              | GET    | N              | Lists complaints                                            |
| 21  | `10.0.2.2:3000` | `/api/Complaints`                              | POST   | N              | Files a complaint                                           |
| 22  | `10.0.2.2:3000` | `/api/Deliverys`                               | GET    | N              | Lists delivery methods                                      |
| 23  | `10.0.2.2:3000` | `/api/Deliverys/{id}`                          | GET    | N              | Returns one delivery method                                 |
| 24  | `10.0.2.2:3000` | `/api/Feedbacks`                               | GET    | N              | Lists product feedback                                      |
| 25  | `10.0.2.2:3000` | `/api/Feedbacks`                               | POST   | N              | Creates a feedback entry                                    |
| 26  | `10.0.2.2:3000` | `/api/Hints`                                   | GET    | N              | Lists challenge hints                                       |
| 27  | `10.0.2.2:3000` | `/api/Products`                                | GET    | N              | Lists all products                                          |
| 28  | `10.0.2.2:3000` | `/api/Products/{id}`                           | GET    | N              | Returns one product by id                                   |
| 29  | `10.0.2.2:3000` | `/api/Quantitys`                               | GET    | N              | Lists stock quantities                                      |
| 30  | `10.0.2.2:3000` | `/api/Recycles`                                | GET    | Y              | Lists recycling requests                                    |
| 31  | `10.0.2.2:3000` | `/api/Recycles`                                | POST   | Y              | Creates a recycling request                                 |
| 32  | `10.0.2.2:3000` | `/api/SecurityAnswers`                         | POST   | N              | Stores a security question answer                           |
| 33  | `10.0.2.2:3000` | `/api/SecurityQuestions`                       | GET    | N              | Lists password-reset security questions                     |
| 34  | `10.0.2.2:3000` | `/api/Users`                                   | GET    | N              | Lists user accounts                                         |
| 35  | `10.0.2.2:3000` | `/api/Users`                                   | POST   | N              | Registers a new user account                                |
| 36  | `10.0.2.2:3000` | `/assets`                                      | GET    | N              | Static assets root (301 to /assets/)                        |
| 37  | `10.0.2.2:3000` | `/basket`                                      | GET    | N              | Shopping basket page (SPA route)                            |
| 38  | `10.0.2.2:3000` | `/chatbot`                                     | GET    | N              | Chatbot page (SPA route)                                    |
| 39  | `10.0.2.2:3000` | `/chatbot/conversation`                        | GET    | N              | Chatbot conversation view (SPA route)                       |
| 40  | `10.0.2.2:3000` | `/coding-challenge`                            | GET    | N              | Coding challenge page (SPA route)                           |
| 41  | `10.0.2.2:3000` | `/complain`                                    | GET    | N              | Complaint form (SPA route)                                  |
| 42  | `10.0.2.2:3000` | `/contact`                                     | GET    | N              | Contact page (SPA route)                                    |
| 43  | `10.0.2.2:3000` | `/dataerasure`                                 | GET    | N              | GDPR data-erasure form (SPA route)                          |
| 44  | `10.0.2.2:3000` | `/dataerasure`                                 | POST   | N              | Submits a data-erasure request by email                     |
| 45  | `10.0.2.2:3000` | `/delivery-method`                             | GET    | N              | Delivery-method selection (SPA route)                       |
| 46  | `10.0.2.2:3000` | `/deluxe-membership`                           | GET    | N              | Deluxe membership page (SPA route)                          |
| 47  | `10.0.2.2:3000` | `/forgot-password`                             | GET    | N              | Password-reset request form (SPA route)                     |
| 48  | `10.0.2.2:3000` | `/ftp`                                         | GET    | N              | Directory listing of the hidden FTP share                   |
| 49  | `10.0.2.2:3000` | `/login`                                       | GET    | N              | Login page (SPA route)                                      |
| 50  | `10.0.2.2:3000` | `/media`                                       | GET    | N              | Media root (301 to /media/)                                 |
| 51  | `10.0.2.2:3000` | `/order-completion`                            | GET    | N              | Order confirmation page (SPA route)                         |
| 52  | `10.0.2.2:3000` | `/order-history`                               | GET    | N              | Order history page (SPA route)                              |
| 53  | `10.0.2.2:3000` | `/order-summary`                               | GET    | N              | Order summary page (SPA route)                              |
| 54  | `10.0.2.2:3000` | `/payment`                                     | GET    | N              | Payment page (SPA route)                                    |
| 55  | `10.0.2.2:3000` | `/photo-wall`                                  | GET    | N              | Shared photo wall (SPA route)                               |
| 56  | `10.0.2.2:3000` | `/profile`                                     | GET    | N              | User profile page (SPA route)                               |
| 57  | `10.0.2.2:3000` | `/profile/image/file`                          | POST   | Y              | Uploads a profile image                                     |
| 58  | `10.0.2.2:3000` | `/promotion`                                   | GET    | N              | Promotional marketing page                                  |
| 59  | `10.0.2.2:3000` | `/recycle`                                     | GET    | N              | Recycling request form (SPA route)                          |
| 60  | `10.0.2.2:3000` | `/redirect`                                    | GET    | N              | Outbound redirect endpoint; takes a `to` parameter          |
| 61  | `10.0.2.2:3000` | `/register`                                    | GET    | N              | Registration form (SPA route)                               |
| 62  | `10.0.2.2:3000` | `/rest/2fa/setup`                              | POST   | Y              | Sets up TOTP two-factor authentication                      |
| 63  | `10.0.2.2:3000` | `/rest/2fa/status`                             | GET    | Y              | Returns 2FA status                                          |
| 64  | `10.0.2.2:3000` | `/rest/admin`                                  | GET    | N              | Admin base route                                            |
| 65  | `10.0.2.2:3000` | `/rest/admin/application-configuration`        | GET    | N              | Returns the application configuration                       |
| 66  | `10.0.2.2:3000` | `/rest/admin/application-version`              | GET    | N              | Returns the application version                             |
| 67  | `10.0.2.2:3000` | `/rest/basket/{id}`                            | GET    | Y              | Returns a basket by id                                      |
| 68  | `10.0.2.2:3000` | `/rest/basket/{id}/checkout`                   | POST   | Y              | Places an order for the basket                              |
| 69  | `10.0.2.2:3000` | `/rest/captcha`                                | GET    | N              | Issues a text captcha challenge                             |
| 70  | `10.0.2.2:3000` | `/rest/chat`                                   | POST   | N              | Sends a chatbot message (streams SSE)                       |
| 71  | `10.0.2.2:3000` | `/rest/continue-code`                          | GET    | N              | Issues a continue code                                      |
| 72  | `10.0.2.2:3000` | `/rest/continue-code-findIt`                   | GET    | N              | Issues a find-it continue code                              |
| 73  | `10.0.2.2:3000` | `/rest/continue-code-findIt/apply`             | PUT    | N              | Applies a find-it continue code                             |
| 74  | `10.0.2.2:3000` | `/rest/continue-code-fixIt`                    | GET    | N              | Issues a fix-it continue code                               |
| 75  | `10.0.2.2:3000` | `/rest/continue-code-fixIt/apply`              | PUT    | N              | Applies a fix-it continue code                              |
| 76  | `10.0.2.2:3000` | `/rest/continue-code/apply`                    | PUT    | N              | Applies a continue code                                     |
| 77  | `10.0.2.2:3000` | `/rest/country-mapping`                        | GET    | N              | Maps countries to delivery prices                           |
| 78  | `10.0.2.2:3000` | `/rest/deluxe-membership`                      | GET    | N              | Returns deluxe membership status                            |
| 79  | `10.0.2.2:3000` | `/rest/deluxe-membership`                      | POST   | N              | Upgrades the user to deluxe membership                      |
| 80  | `10.0.2.2:3000` | `/rest/image-captcha`                          | GET    | N              | Issues an image captcha                                     |
| 81  | `10.0.2.2:3000` | `/rest/languages`                              | GET    | N              | Lists UI languages                                          |
| 82  | `10.0.2.2:3000` | `/rest/memories`                               | GET    | Y              | Lists shared photo memories                                 |
| 83  | `10.0.2.2:3000` | `/rest/memories`                               | POST   | Y              | Uploads a photo memory                                      |
| 84  | `10.0.2.2:3000` | `/rest/order-history`                          | GET    | Y              | Lists the user's past orders                                |
| 85  | `10.0.2.2:3000` | `/rest/passkey/credentials`                    | GET    | Y              | Lists registered passkeys                                   |
| 86  | `10.0.2.2:3000` | `/rest/passkey/register-options`               | GET    | Y              | Returns WebAuthn registration options                       |
| 87  | `10.0.2.2:3000` | `/rest/products`                               | PATCH  | N              | Partially updates a product                                 |
| 88  | `10.0.2.2:3000` | `/rest/products`                               | POST   | N              | Creates a product                                           |
| 89  | `10.0.2.2:3000` | `/rest/products/search`                        | GET    | N              | Searches products by query                                  |
| 90  | `10.0.2.2:3000` | `/rest/products/{id}/reviews`                  | GET    | N              | Lists reviews for a product                                 |
| 91  | `10.0.2.2:3000` | `/rest/products/{id}/reviews`                  | PUT    | Y              | Creates or updates a product review                         |
| 92  | `10.0.2.2:3000` | `/rest/repeat-notification`                    | GET    | N              | Returns repeat-notification state                           |
| 93  | `10.0.2.2:3000` | `/rest/saveLoginIp`                            | GET    | N              | Records the login IP                                        |
| 94  | `10.0.2.2:3000` | `/rest/track-order/{id}`                       | GET    | N              | Returns order status by tracking id                         |
| 95  | `10.0.2.2:3000` | `/rest/user`                                   | POST   | Y              | Submits a GDPR erasure request for the user                 |
| 96  | `10.0.2.2:3000` | `/rest/user/authentication-details`            | GET    | Y              | Returns authentication details                              |
| 97  | `10.0.2.2:3000` | `/rest/user/change-password`                   | GET    | Y              | Changes password via query parameters                       |
| 98  | `10.0.2.2:3000` | `/rest/user/data-export`                       | POST   | Y              | Exports the authenticated user's data                       |
| 99  | `10.0.2.2:3000` | `/rest/user/login`                             | POST   | N              | Authenticates a user and returns a JWT                      |
| 100 | `10.0.2.2:3000` | `/rest/user/logout`                            | POST   | N              | Invalidates the current session                             |
| 101 | `10.0.2.2:3000` | `/rest/user/reset-password`                    | POST   | N              | Resets a password using the security answer                 |
| 102 | `10.0.2.2:3000` | `/rest/user/security-question`                 | GET    | N              | Returns a user's security question by email                 |
| 103 | `10.0.2.2:3000` | `/rest/user/whoami`                            | GET    | Y              | Returns the authenticated user's identity                   |
| 104 | `10.0.2.2:3000` | `/rest/wallet/balance`                         | GET    | Y              | Returns the wallet balance                                  |
| 105 | `10.0.2.2:3000` | `/rest/wallet/balance`                         | PUT    | Y              | Tops up the wallet                                          |
| 106 | `10.0.2.2:3000` | `/rest/web3`                                   | GET    | N              | Web3 wallet integration state                               |
| 107 | `10.0.2.2:3000` | `/robots.txt`                                  | GET    | N              | Robots policy; points crawlers at the hidden /ftp directory |
| 108 | `10.0.2.2:3000` | `/saved-payment-methods`                       | GET    | N              | Saved payment methods page (SPA route)                      |
| 109 | `10.0.2.2:3000` | `/score-board`                                 | GET    | N              | Challenge score board (SPA route)                           |
| 110 | `10.0.2.2:3000` | `/search`                                      | GET    | N              | Product search results (SPA route)                          |
| 111 | `10.0.2.2:3000` | `/security.txt`                                | GET    | N              | Security contact policy (RFC 9116)                          |
| 112 | `10.0.2.2:3000` | `/track-result`                                | GET    | N              | Order tracking form (SPA route)                             |
| 113 | `10.0.2.2:3000` | `/track-result/new`                            | GET    | N              | New tracking result view (SPA route)                        |
| 114 | `10.0.2.2:3000` | `/video`                                       | GET    | N              | Promotional video asset (~2.2 MB)                           |
| 115 | `10.0.2.2:3000` | `/wallet`                                      | GET    | N              | Wallet page (SPA route)                                     |
| 116 | `10.0.2.2:8888` | `/%F0%9F%91%A4`                                | GET    | N              | Smiley route (🙤) served by the SPA                          |
| 117 | `10.0.2.2:8888` | `/%F0%9F%A4%96`                                | GET    | N              | Smiley route (🤖) served by the SPA                         |
| 118 | `10.0.2.2:8888` | `/chatbot/genai/reset`                         | POST   | N              | Resets the chatbot conversation                             |
| 119 | `10.0.2.2:8888` | `/chatbot/genai/state`                         | GET    | N              | Returns the chatbot conversation state                      |
| 120 | `10.0.2.2:8888` | `/community/api/v2/community/posts/recent`     | GET    | N              | Lists recent community posts                                |
| 121 | `10.0.2.2:8888` | `/community/api/v2/community/posts/{id}`       | GET    | N              | Returns one community post                                  |
| 122 | `10.0.2.2:8888` | `/identity/api/auth/login`                     | POST   | N              | Authenticates a user by email and password                  |
| 123 | `10.0.2.2:8888` | `/identity/api/auth/verify`                    | POST   | N              | Verifies an OTP sent after login                            |
| 124 | `10.0.2.2:8888` | `/identity/api/v2/user/dashboard`              | GET    | Y              | Returns the logged-in user's dashboard                      |
| 125 | `10.0.2.2:8888` | `/identity/api/v2/user/pictures`               | POST   | Y              | Uploads a user profile picture                              |
| 126 | `10.0.2.2:8888` | `/identity/api/v2/user/videos/{id}`            | GET    | Y              | Returns a video report for the user                         |
| 127 | `10.0.2.2:8888` | `/identity/api/v2/vehicle/add_vehicle`         | POST   | Y              | Registers a vehicle to the account                          |
| 128 | `10.0.2.2:8888` | `/identity/api/v2/vehicle/resend_email`        | POST   | Y              | Resends the vehicle-ownership verification email            |
| 129 | `10.0.2.2:8888` | `/identity/api/v2/vehicle/vehicles`            | GET    | Y              | Lists the user's vehicles                                   |
| 130 | `10.0.2.2:8888` | `/identity/api/v2/vehicle/{id}/location`       | GET    | Y              | Returns a vehicle's last known location                     |
| 131 | `10.0.2.2:8888` | `/login`                                       | GET    | N              | Login page (SPA route)                                      |
| 132 | `10.0.2.2:8888` | `/service-report`                              | GET    | N              | Monthly service report page (SPA route)                     |
| 133 | `10.0.2.2:8888` | `/workshop/api/mechanic`                       | GET    | N              | Lists mechanics                                             |
| 134 | `10.0.2.2:8888` | `/workshop/api/mechanic/download_report`       | GET    | N              | Downloads a report PDF by vehicle id                        |
| 135 | `10.0.2.2:8888` | `/workshop/api/mechanic/mechanic_report`       | GET    | N              | Returns a mechanic's report                                 |
| 136 | `10.0.2.2:8888` | `/workshop/api/merchant/contact_mechanic`      | POST   | Y              | Sends a report request to a mechanic                        |
| 137 | `10.0.2.2:8888` | `/workshop/api/merchant/service_requests/{id}` | GET    | Y              | Returns one service request by number                       |
| 138 | `10.0.2.2:8888` | `/workshop/api/shop/orders`                    | POST   | Y              | Places a shop order                                         |
| 139 | `10.0.2.2:8888` | `/workshop/api/shop/orders/all`                | GET    | Y              | Lists orders for the user                                   |
| 140 | `10.0.2.2:8888` | `/workshop/api/shop/orders/return_order`       | POST   | Y              | Requests a refund for an order                              |
| 141 | `10.0.2.2:8888` | `/workshop/api/shop/orders/{id}`               | GET    | Y              | Returns one order by id                                     |
| 142 | `10.0.2.2:8888` | `/workshop/api/shop/products`                  | GET    | N              | Lists workshop shop products                                |
| 143 | `10.0.2.2:8888` | `/workshop/api/shop/return_qr_code`            | GET    | Y              | Returns the QR code for returning an order                  |
