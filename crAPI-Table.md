| #   | Target          | Path                                                  | Method | Requires login | What it does                                     |
| --- | --------------- | ----------------------------------------------------- | ------ | -------------- | ------------------------------------------------ |
| 1   | `10.0.2.2:8025` | `/`                                                   | GET    | N              | MailHog web UI                                   |
| 2   | `10.0.2.2:8025` | `/api/v1/messages/{id}`                               | GET    | N              | Returns one captured message                     |
| 3   | `10.0.2.2:8025` | `/api/v2/messages`                                    | GET    | N              | Lists captured messages                          |
| 4   | `10.0.2.2:8025` | `/api/v2/websocket`                                   | GET    | N              | WebSocket endpoint for live message updates      |
| 5   | `10.0.2.2:8888` | `/`                                                   | GET    | Y              | SPA route (React client)                         |
| 6   | `10.0.2.2:8888` | `/change-email`                                       | GET    | Y              | SPA route (React client)                         |
| 7   | `10.0.2.2:8888` | `/change-phone-number`                                | GET    | Y              | SPA route (React client)                         |
| 8   | `10.0.2.2:8888` | `/chatbot/genai/ask`                                  | POST   | Y              | Sends a question to the chatbot                  |
| 9   | `10.0.2.2:8888` | `/chatbot/genai/init`                                 | POST   | Y              | Initialises a chatbot conversation               |
| 10  | `10.0.2.2:8888` | `/chatbot/genai/reset`                                | POST   | Y              | Resets the chatbot conversation                  |
| 11  | `10.0.2.2:8888` | `/chatbot/genai/state`                                | GET    | Y              | Returns the chatbot conversation state           |
| 12  | `10.0.2.2:8888` | `/community`                                          | GET    | N              | 301 -> /community/ (redirect, no trailing slash) |
| 13  | `10.0.2.2:8888` | `/community/api/v2/community/posts`                   | POST   | Y              | Creates a community post                         |
| 14  | `10.0.2.2:8888` | `/community/api/v2/community/posts/recent`            | GET    | Y              | Lists recent community posts                     |
| 15  | `10.0.2.2:8888` | `/community/api/v2/community/posts/{id}`              | GET    | Y              | Returns one community post                       |
| 16  | `10.0.2.2:8888` | `/community/api/v2/community/posts/{id}/comment`      | POST   | Y              | Adds a comment to a community post               |
| 17  | `10.0.2.2:8888` | `/community/api/v2/coupon/validate-coupon`            | POST   | Y              | Validates a coupon code                          |
| 18  | `10.0.2.2:8888` | `/contact-mechanic`                                   | GET    | Y              | SPA route (React client)                         |
| 19  | `10.0.2.2:8888` | `/dashboard`                                          | GET    | Y              | SPA route (React client)                         |
| 20  | `10.0.2.2:8888` | `/forgot-password`                                    | GET    | Y              | SPA route (React client)                         |
| 21  | `10.0.2.2:8888` | `/forum`                                              | GET    | Y              | SPA route (React client)                         |
| 22  | `10.0.2.2:8888` | `/identity`                                           | GET    | N              | 301 -> /identity/ (redirect, no trailing slash)  |
| 23  | `10.0.2.2:8888` | `/identity/api/auth/forget-password`                  | POST   | N              | Sends a password-reset OTP by email              |
| 24  | `10.0.2.2:8888` | `/identity/api/auth/login`                            | POST   | N              | Authenticates a user by email and password       |
| 25  | `10.0.2.2:8888` | `/identity/api/auth/signup`                           | POST   | N              | Registers a new user account                     |
| 26  | `10.0.2.2:8888` | `/identity/api/auth/unlock`                           | POST   | N              | Unlocks an account after failed login attempts   |
| 27  | `10.0.2.2:8888` | `/identity/api/auth/v3/check-otp`                     | POST   | N              | Checks a one-time passcode                       |
| 28  | `10.0.2.2:8888` | `/identity/api/auth/v4.0/user/login-with-token`       | POST   | Y              | Logs in with a long-lived token                  |
| 29  | `10.0.2.2:8888` | `/identity/api/auth/verify`                           | POST   | N              | Verifies an authentication token                 |
| 30  | `10.0.2.2:8888` | `/identity/api/v2/user/change-email`                  | POST   | Y              | Changes the account email address                |
| 31  | `10.0.2.2:8888` | `/identity/api/v2/user/change-phone-number`           | POST   | Y              | Changes the account phone number                 |
| 32  | `10.0.2.2:8888` | `/identity/api/v2/user/dashboard`                     | GET    | Y              | Returns the logged-in user's dashboard           |
| 33  | `10.0.2.2:8888` | `/identity/api/v2/user/pictures`                      | POST   | Y              | Uploads a profile picture                        |
| 34  | `10.0.2.2:8888` | `/identity/api/v2/user/reset-password`                | POST   | Y              | Resets the password using an OTP token           |
| 35  | `10.0.2.2:8888` | `/identity/api/v2/user/verify-email-token`            | POST   | Y              | Verifies an email-verification token             |
| 36  | `10.0.2.2:8888` | `/identity/api/v2/user/verify-phone-otp`              | POST   | Y              | Verifies the phone number with an OTP            |
| 37  | `10.0.2.2:8888` | `/identity/api/v2/user/videos`                        | POST   | Y              | Uploads a video report                           |
| 38  | `10.0.2.2:8888` | `/identity/api/v2/user/videos/convert_video`          | POST   | Y              | Converts an uploaded video report                |
| 39  | `10.0.2.2:8888` | `/identity/api/v2/user/videos/{id}`                   | GET    | Y              | Returns one video report by id                   |
| 40  | `10.0.2.2:8888` | `/identity/api/v2/user/videos/{id}`                   | POST   | Y              | Renames a video report                           |
| 41  | `10.0.2.2:8888` | `/identity/api/v2/vehicle/add_vehicle`                | POST   | Y              | Registers a vehicle to the account               |
| 42  | `10.0.2.2:8888` | `/identity/api/v2/vehicle/resend_email`               | POST   | Y              | Resends the vehicle-ownership verification email |
| 43  | `10.0.2.2:8888` | `/identity/api/v2/vehicle/vehicles`                   | GET    | Y              | Lists the user's vehicles                        |
| 44  | `10.0.2.2:8888` | `/identity/api/v2/vehicle/{id}/location`              | GET    | Y              | Returns a vehicle's last known location          |
| 45  | `10.0.2.2:8888` | `/images`                                             | GET    | N              | 301 -> /images/ (redirect, no trailing slash)    |
| 46  | `10.0.2.2:8888` | `/login`                                              | GET    | Y              | SPA route (React client)                         |
| 47  | `10.0.2.2:8888` | `/mechanic-dashboard`                                 | GET    | Y              | SPA route (React client)                         |
| 48  | `10.0.2.2:8888` | `/mechanic-service`                                   | GET    | Y              | SPA route (React client)                         |
| 49  | `10.0.2.2:8888` | `/my-profile`                                         | GET    | Y              | SPA route (React client)                         |
| 50  | `10.0.2.2:8888` | `/new-post`                                           | GET    | Y              | SPA route (React client)                         |
| 51  | `10.0.2.2:8888` | `/orders`                                             | GET    | Y              | SPA route (React client)                         |
| 52  | `10.0.2.2:8888` | `/past-orders`                                        | GET    | Y              | SPA route (React client)                         |
| 53  | `10.0.2.2:8888` | `/post`                                               | GET    | Y              | SPA route (React client)                         |
| 54  | `10.0.2.2:8888` | `/reset-password`                                     | GET    | Y              | SPA route (React client)                         |
| 55  | `10.0.2.2:8888` | `/service-report`                                     | GET    | Y              | SPA route (React client)                         |
| 56  | `10.0.2.2:8888` | `/shop`                                               | GET    | Y              | SPA route (React client)                         |
| 57  | `10.0.2.2:8888` | `/signup`                                             | GET    | Y              | SPA route (React client)                         |
| 58  | `10.0.2.2:8888` | `/static`                                             | GET    | N              | 301 -> /static/ (redirect, no trailing slash)    |
| 59  | `10.0.2.2:8888` | `/unlock`                                             | GET    | Y              | SPA route (React client)                         |
| 60  | `10.0.2.2:8888` | `/vehicle-service-dashboard`                          | GET    | Y              | SPA route (React client)                         |
| 61  | `10.0.2.2:8888` | `/verify-vehicle`                                     | GET    | Y              | SPA route (React client)                         |
| 62  | `10.0.2.2:8888` | `/workshop`                                           | GET    | N              | 301 -> /workshop/ (redirect, no trailing slash)  |
| 63  | `10.0.2.2:8888` | `/workshop/api/mechanic`                              | GET    | Y              | Lists available mechanics                        |
| 64  | `10.0.2.2:8888` | `/workshop/api/mechanic/download_report`              | GET    | Y              | Downloads a service report PDF                   |
| 65  | `10.0.2.2:8888` | `/workshop/api/mechanic/mechanic_report`              | GET    | Y              | Returns a service report                         |
| 66  | `10.0.2.2:8888` | `/workshop/api/mechanic/receive_report`               | POST   | Y              | Mechanic endpoint that receives a report         |
| 67  | `10.0.2.2:8888` | `/workshop/api/mechanic/service_request/{id}`         | GET    | Y              | Returns one service request by id                |
| 68  | `10.0.2.2:8888` | `/workshop/api/mechanic/service_request/{id}`         | POST   | Y              | Updates a service request's status               |
| 69  | `10.0.2.2:8888` | `/workshop/api/mechanic/service_request/{id}/comment` | POST   | Y              | Adds a comment to a service request              |
| 70  | `10.0.2.2:8888` | `/workshop/api/mechanic/service_requests`             | GET    | Y              | Lists service requests for the mechanic          |
| 71  | `10.0.2.2:8888` | `/workshop/api/merchant/contact_mechanic`             | POST   | Y              | Sends a service request to a mechanic            |
| 72  | `10.0.2.2:8888` | `/workshop/api/merchant/service_requests/{id}`        | GET    | Y              | Lists service requests for a vehicle by VIN      |
| 73  | `10.0.2.2:8888` | `/workshop/api/shop/apply_coupon`                     | POST   | Y              | Applies a coupon to an order                     |
| 74  | `10.0.2.2:8888` | `/workshop/api/shop/orders`                           | POST   | Y              | Places a shop order                              |
| 75  | `10.0.2.2:8888` | `/workshop/api/shop/orders/all`                       | GET    | Y              | Lists the user's orders                          |
| 76  | `10.0.2.2:8888` | `/workshop/api/shop/orders/return_order`              | POST   | Y              | Requests an order refund                         |
| 77  | `10.0.2.2:8888` | `/workshop/api/shop/orders/{id}`                      | GET    | Y              | Returns one order by id                          |
| 78  | `10.0.2.2:8888` | `/workshop/api/shop/products`                         | GET    | Y              | Lists workshop shop products                     |
