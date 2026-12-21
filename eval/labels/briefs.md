# Ghi chú để gán nhãn: 29 finding injection trên Juice Shop

Source: juice-shop commit `2ce4a9b3f`. Số `#` là trường `index` trong `juice_shop.json`; file quét tương ứng ghi ở trường `scan`.
Tài liệu chỉ ghi dữ kiện, không kết luận lỗi thật hay báo nhầm. Dòng Semgrep báo được đánh dấu `>`;
đoạn code lấy thêm 15 dòng mỗi phía. Số dòng `server.ts` là chỗ gắn route.

## Phần dùng chung

<a id="c1"></a>

### C1. appendUserId

`lib/insecurity.ts` dòng 175-184

```ts
  175 export const appendUserId = () => {
  176   return (req: Request, res: Response, next: NextFunction) => {
  177     try {
  178       req.body.UserId = authenticatedUsers.tokenMap[utils.jwtFrom(req)].data.id
  179       next()
  180     } catch (error: unknown) {
  181       res.status(401).json({ status: 'error', message: utils.getErrorMessage(error) })
  182     }
  183   }
  184 }
```

<a id="c2"></a>

### C2. Cách body được parse

`server.ts` dòng 337-337

```ts
  337   app.use(express.urlencoded({ extended: true }))
```

`server.ts` dòng 344-357

```ts
  344   app.use(express.text({ type: '*/*' }))
  345   app.use(function jsonParser (req: Request, res: Response, next: NextFunction) {
  346     // @ts-expect-error FIXME intentionally saving original request in this property
  347     req.rawBody = req.body
  348     if (req.headers['content-type']?.includes('application/json')) {
  349       if (!req.body) {
  350         req.body = {}
  351       }
  352       if (req.body !== Object(req.body)) { // Expensive workaround for 500 errors during Frisby test run (see #640)
  353         req.body = JSON.parse(req.body)
  354       }
  355     }
  356     next()
  357   })
```

<a id="c3"></a>

### C3. Hàm làm sạch HTML (sanitize-html 1.4.2)

`lib/insecurity.ts` dòng 58-68

```ts
   58 export const sanitizeHtml = (html: string) => sanitizeHtmlLib(html)
   59 export const sanitizeLegacy = (input = '') => input.replace(/<(?:\w+)\W+?[\w]/gi, '')
   60 export const sanitizeFilename = (filename: string) => sanitizeFilenameLib(filename)
   61 export const sanitizeSecure = (html: string): string => {
   62   const sanitized = sanitizeHtml(html)
   63   if (sanitized === html) {
   64     return html
   65   } else {
   66     return sanitizeSecure(sanitized)
   67   }
   68 }
```

<a id="c4"></a>

### C4. hash

`lib/insecurity.ts` dòng 41-41

```ts
   41 export const hash = (data: string) => crypto.createHash('md5').update(data).digest('hex')
```

<a id="c5"></a>

### C5. trunc

`lib/utils.ts` dòng 56-59

```ts
   56 export const trunc = function (str: string, length: number) {
   57   str = str.replace(/(\r\n|\n|\r)/gm, '')
   58   return (str.length > length) ? str.substr(0, length - 1) + '...' : str
   59 }
```

## #40 · nosql_injection · routes/address.ts:18

Rule `node_nosqli_injection`, Semgrep báo dòng 18. Nguồn: `eval/data/semgrep_juice_shop.json`, index 40.

`routes/address.ts` dòng 3-33

```ts
    3  * SPDX-License-Identifier: MIT
    4  */
    5
    6 import { type Request, type Response } from 'express'
    7 import { AddressModel } from '../models/address'
    8
    9 export function getAddress () {
   10   return async (req: Request, res: Response) => {
   11     const addresses = await AddressModel.findAll({ where: { UserId: req.body.UserId } })
   12     res.status(200).json({ status: 'success', data: addresses })
   13   }
   14 }
   15
   16 export function getAddressById () {
   17   return async (req: Request, res: Response) => {
>  18     const address = await AddressModel.findOne({ where: { id: req.params.id, UserId: req.body.UserId } })
   19     if (address != null) {
   20       res.status(200).json({ status: 'success', data: address })
   21     } else {
   22       res.status(400).json({ status: 'error', data: 'Malicious activity detected.' })
   23     }
   24   }
   25 }
   26
   27 export function delAddressById () {
   28   return async (req: Request, res: Response) => {
   29     const address = await AddressModel.destroy({ where: { id: req.params.id, UserId: req.body.UserId } })
   30     if (address) {
   31       res.status(200).json({ status: 'success', data: 'Address deleted successfully.' })
   32     } else {
   33       res.status(400).json({ status: 'error', data: 'Malicious activity detected.' })
```

**Nguồn dữ liệu**

- Route: `GET /api/Addresss/:id` (server.ts:482).
- `req.params.id`: đoạn URL do client gửi.
- `req.body.UserId`: do middleware gán. `security.appendUserId()` gán đè `req.body.UserId` = id của người dùng tra theo token ([C1](#c1)).

**Kiểm tra / làm sạch**

- Không có kiểm tra kiểu hay định dạng cho `req.params.id` trong handler.
- Hai giá trị được đưa vào object `where` của Sequelize (SQLite).

## #41 · nosql_injection · routes/basket.ts:19

Rule `node_nosqli_injection`, Semgrep báo dòng 19. Nguồn: `eval/data/semgrep_juice_shop.json`, index 41.

`routes/basket.ts` dòng 4-34

```ts
    4  */
    5
    6 import { type Request, type Response, type NextFunction } from 'express'
    7 import { ProductModel } from '../models/product'
    8 import { BasketModel } from '../models/basket'
    9 import * as challengeUtils from '../lib/challengeUtils'
   10
   11 import * as utils from '../lib/utils'
   12 import * as security from '../lib/insecurity'
   13 import { challenges } from '../data/datacache'
   14
   15 export function retrieveBasket () {
   16   return async (req: Request, res: Response, next: NextFunction) => {
   17     try {
   18       const id = req.params.id
>  19       const basket = await BasketModel.findOne({ where: { id }, include: [{ model: ProductModel, paranoid: false, as: 'Products' }] })
   20       /* jshint eqeqeq:false */
   21       challengeUtils.solveIf(challenges.basketAccessChallenge, () => {
   22         const user = security.authenticatedUsers.from(req)
   23         const isValidId = id && id !== 'undefined' && id !== 'null' && id !== 'NaN'
   24         return user && isValidId && user.bid && user?.bid != parseInt(id, 10) // eslint-disable-line eqeqeq
   25       })
   26       if (((basket?.Products) != null) && basket.Products.length > 0) {
   27         for (let i = 0; i < basket.Products.length; i++) {
   28           basket.Products[i].name = req.__(basket.Products[i].name)
   29         }
   30       }
   31
   32       res.json(utils.queryResultToJson(basket))
   33     } catch (error) {
   34       next(error)
```

**Nguồn dữ liệu**

- Route: `GET /rest/basket/:id` (server.ts:640).
- `req.params.id`: đoạn URL do client gửi.

**Kiểm tra / làm sạch**

- Middleware trước handler: `isAuthorized()` và `appendUserId()` trên `/rest/basket` (server.ts:386).
- Không có kiểm tra kiểu hay định dạng cho `id` trước truy vấn (`parseInt` ở dòng 24 chỉ dùng cho việc ghi nhận challenge).
- `id` được đưa vào object `where` của Sequelize (SQLite).

## #42 · nosql_injection · routes/basketItems.ts:68

Rule `node_nosqli_injection`, Semgrep báo dòng 68. Nguồn: `eval/data/semgrep_juice_shop.json`, index 42.

`routes/basketItems.ts` dòng 53-83

```ts
   53       }
   54     }
   55   }
   56 }
   57
   58 export function quantityCheckBeforeBasketItemAddition () {
   59   return (req: Request, res: Response, next: NextFunction) => {
   60     void quantityCheck(req, res, next, req.body.ProductId, req.body.quantity).catch((error: Error) => {
   61       next(error)
   62     })
   63   }
   64 }
   65 export function quantityCheckBeforeBasketItemUpdate () {
   66   return async (req: Request, res: Response, next: NextFunction) => {
   67     try {
>  68       const item = await BasketItemModel.findOne({ where: { id: req.params.id } })
   69       const user = security.authenticatedUsers.from(req)
   70       challengeUtils.solveIf(challenges.basketManipulateChallenge, () => { return user && req.body.BasketId && user.bid != req.body.BasketId }) // eslint-disable-line eqeqeq
   71       if (req.body.quantity) {
   72         if (item == null) {
   73           throw new Error('No such item found!')
   74         }
   75         void quantityCheck(req, res, next, item.ProductId, req.body.quantity).catch((error: Error) => {
   76           next(error)
   77         })
   78       } else {
   79         next()
   80       }
   81     } catch (error) {
   82       next(error)
   83     }
```

**Nguồn dữ liệu**

- Route: `PUT /api/BasketItems/:id` (server.ts:456).
- `req.params.id`: đoạn URL do client gửi.

**Kiểm tra / làm sạch**

- Middleware trước handler: `isAuthorized()` (server.ts:388-389), `appendUserId()` (server.ts:456).
- Không có kiểm tra kiểu hay định dạng cho `req.params.id`.
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #48 · nosql_injection · routes/captcha.ts:37

Rule `node_nosqli_injection`, Semgrep báo dòng 37. Nguồn: `eval/data/semgrep_juice_shop.json`, index 48.

`routes/captcha.ts` dòng 22-46

```ts
   22     const answer = eval(expression).toString() // eslint-disable-line no-eval
   23
   24     const captcha = {
   25       captchaId,
   26       captcha: expression,
   27       answer
   28     }
   29     const captchaInstance = CaptchaModel.build(captcha)
   30     await captchaInstance.save()
   31     res.json(captcha)
   32   }
   33 }
   34
   35 export const verifyCaptcha = () => async (req: Request, res: Response, next: NextFunction) => {
   36   try {
>  37     const captcha = await CaptchaModel.findOne({ where: { captchaId: req.body.captchaId } })
   38     if ((captcha != null) && req.body.captcha === captcha.answer) {
   39       next()
   40     } else {
   41       res.status(401).send(res.__('Wrong answer to CAPTCHA. Please try again.'))
   42     }
   43   } catch (error) {
   44     next(error)
   45   }
   46 }
```

**Nguồn dữ liệu**

- Route: `POST /api/Feedbacks` (server.ts:434), middleware `verifyCaptcha()`.
- `req.body.captchaId`: body do client gửi. Body JSON được `JSON.parse` ([C2](#c2)) nên giá trị có thể là chuỗi, số, mảng hoặc object.

**Kiểm tra / làm sạch**

- Route không gắn `isAuthorized` hay `appendUserId`.
- Không có kiểm tra kiểu cho `captchaId` trước truy vấn. `verify.forgedFeedbackChallenge()` chạy trước (server.ts:432).
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #50 · nosql_injection · routes/dataErasure.ts:34

Rule `node_nosqli_injection`, Semgrep báo dòng 34-39. Nguồn: `eval/data/semgrep_juice_shop.json`, index 50.

`routes/dataErasure.ts` dòng 19-54

```ts
   19
   20 const entities = new Entities()
   21
   22 const router = express.Router()
   23
   24 router.get('/', (req: Request, res: Response, next: NextFunction) => {
   25   void (async () => {
   26     const loggedInUser = security.authenticatedUsers.get(req.cookies.token)
   27     if (!loggedInUser) {
   28       next(new Error('Blocked illegal activity by ' + req.socket.remoteAddress))
   29       return
   30     }
   31     const email = loggedInUser.data.email
   32
   33     try {
>  34       const answer = await SecurityAnswerModel.findOne({
>  35         include: [{
>  36           model: UserModel,
>  37           where: { email }
>  38         }]
>  39       })
   40       if (answer == null) {
   41         throw new Error('No answer found!')
   42       }
   43       const question = await SecurityQuestionModel.findByPk(answer.SecurityQuestionId)
   44       if (question == null) {
   45         throw new Error('No question found!')
   46       }
   47
   48       const themeKey = config.get<string>('application.theme') as keyof typeof themes
   49       const theme = themes[themeKey] || themes['bluegrey-lightgreen']
   50       res.render('dataErasureForm', {
   51         userEmail: email,
   52         securityQuestion: question.question,
   53         _title_: entities.encode(config.get<string>('application.name')),
   54         _favicon_: utils.extractFilename(config.get('application.favicon')),
```

**Nguồn dữ liệu**

- Route: `GET /dataerasure/` (server.ts:694).
- `email`: lấy từ `loggedInUser.data.email`, tra theo cookie `token` trong `security.authenticatedUsers` (dòng 26-31). Không đọc trực tiếp từ request.
- Email do người dùng đặt khi đăng ký (`POST /api/Users`).

**Kiểm tra / làm sạch**

- Dòng 27: chặn nếu không tra được người dùng.
- Setter `email` của model User (models/user.ts:59-68): gọi `sanitizeSecure` ([C3](#c3)), trừ khi challenge `persistedXssUserChallenge` đang bật.
- `POST /api/Users` `trim()` email (server.ts:439-450).
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #51 · nosql_injection · routes/delivery.ts:34

Rule `node_nosqli_injection`, Semgrep báo dòng 34. Nguồn: `eval/data/semgrep_juice_shop.json`, index 51.

`routes/delivery.ts` dòng 19-48

```ts
   19           name: method.name,
   20           price: security.isDeluxe(req) ? method.deluxePrice : method.price,
   21           eta: method.eta,
   22           icon: method.icon
   23         })
   24       }
   25       res.status(200).json({ status: 'success', data: sendMethods })
   26     } else {
   27       res.status(400).json({ status: 'error' })
   28     }
   29   }
   30 }
   31
   32 export function getDeliveryMethod () {
   33   return async (req: Request, res: Response, next: NextFunction) => {
>  34     const method = await DeliveryModel.findOne({ where: { id: req.params.id } })
   35     if (method != null) {
   36       const sendMethod = {
   37         id: method.id,
   38         name: method.name,
   39         price: security.isDeluxe(req) ? method.deluxePrice : method.price,
   40         eta: method.eta,
   41         icon: method.icon
   42       }
   43       res.status(200).json({ status: 'success', data: sendMethod })
   44     } else {
   45       res.status(400).json({ status: 'error' })
   46     }
   47   }
   48 }
```

**Nguồn dữ liệu**

- Route: `GET /api/Deliverys/:id` (server.ts:484).
- `req.params.id`: đoạn URL do client gửi.

**Kiểm tra / làm sạch**

- Route không gắn `isAuthorized` hay `appendUserId`.
- Không có kiểm tra kiểu hay định dạng cho `id`.
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #52 · nosql_injection · routes/deluxe.ts:19

Rule `node_nosqli_injection`, Semgrep báo dòng 19. Nguồn: `eval/data/semgrep_juice_shop.json`, index 52.

`routes/deluxe.ts` dòng 4-34

```ts
    4  */
    5
    6 import { type Request, type Response, type NextFunction } from 'express'
    7
    8 import * as challengeUtils from '../lib/challengeUtils'
    9 import { WalletModel } from '../models/wallet'
   10 import { challenges } from '../data/datacache'
   11 import * as security from '../lib/insecurity'
   12 import { UserModel } from '../models/user'
   13 import { CardModel } from '../models/card'
   14 import * as utils from '../lib/utils'
   15
   16 export function upgradeToDeluxe () {
   17   return async (req: Request, res: Response, next: NextFunction) => {
   18     try {
>  19       const user = await UserModel.findOne({ where: { id: req.body.UserId, role: security.roles.customer } })
   20       if (user == null) {
   21         res.status(400).json({ status: 'error', error: 'Something went wrong. Please try again!' })
   22         return
   23       }
   24       if (req.body.paymentMode === 'wallet') {
   25         const wallet = await WalletModel.findOne({ where: { UserId: req.body.UserId } })
   26         if ((wallet != null) && wallet.balance < 49) {
   27           res.status(400).json({ status: 'error', error: 'Insuffienct funds in Wallet' })
   28           return
   29         } else {
   30           await WalletModel.decrement({ balance: 49 }, { where: { UserId: req.body.UserId } })
   31         }
   32       }
   33
   34       if (req.body.paymentMode === 'card') {
```

**Nguồn dữ liệu**

- Route: `POST /rest/deluxe-membership` (server.ts:667).
- `req.body.UserId`: do middleware gán. `security.appendUserId()` gán đè `req.body.UserId` = id của người dùng tra theo token ([C1](#c1)).

**Kiểm tra / làm sạch**

- `appendUserId()` trả 401 nếu không tra được token.
- Truy vấn có thêm điều kiện `role: security.roles.customer`. Sequelize (SQLite).

## #53 · nosql_injection · routes/deluxe.ts:25

Rule `node_nosqli_injection`, Semgrep báo dòng 25. Nguồn: `eval/data/semgrep_juice_shop.json`, index 53.

`routes/deluxe.ts` dòng 10-40

```ts
   10 import { challenges } from '../data/datacache'
   11 import * as security from '../lib/insecurity'
   12 import { UserModel } from '../models/user'
   13 import { CardModel } from '../models/card'
   14 import * as utils from '../lib/utils'
   15
   16 export function upgradeToDeluxe () {
   17   return async (req: Request, res: Response, next: NextFunction) => {
   18     try {
   19       const user = await UserModel.findOne({ where: { id: req.body.UserId, role: security.roles.customer } })
   20       if (user == null) {
   21         res.status(400).json({ status: 'error', error: 'Something went wrong. Please try again!' })
   22         return
   23       }
   24       if (req.body.paymentMode === 'wallet') {
>  25         const wallet = await WalletModel.findOne({ where: { UserId: req.body.UserId } })
   26         if ((wallet != null) && wallet.balance < 49) {
   27           res.status(400).json({ status: 'error', error: 'Insuffienct funds in Wallet' })
   28           return
   29         } else {
   30           await WalletModel.decrement({ balance: 49 }, { where: { UserId: req.body.UserId } })
   31         }
   32       }
   33
   34       if (req.body.paymentMode === 'card') {
   35         const card = await CardModel.findOne({ where: { id: req.body.paymentId, UserId: req.body.UserId } })
   36         if ((card == null) || card.expYear < new Date().getFullYear() || (card.expYear === new Date().getFullYear() && card.expMonth - 1 < new Date().getMonth())) {
   37           res.status(400).json({ status: 'error', error: 'Invalid Card' })
   38           return
   39         }
   40       }
```

**Nguồn dữ liệu**

- Route: `POST /rest/deluxe-membership` (server.ts:667).
- `req.body.UserId`: do middleware gán. `security.appendUserId()` gán đè `req.body.UserId` = id của người dùng tra theo token ([C1](#c1)).
- Nhánh này chạy khi `req.body.paymentMode === 'wallet'`.

**Kiểm tra / làm sạch**

- `appendUserId()` trả 401 nếu không tra được token.
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #54 · nosql_injection · routes/deluxe.ts:35

Rule `node_nosqli_injection`, Semgrep báo dòng 35. Nguồn: `eval/data/semgrep_juice_shop.json`, index 54.

`routes/deluxe.ts` dòng 20-50

```ts
   20       if (user == null) {
   21         res.status(400).json({ status: 'error', error: 'Something went wrong. Please try again!' })
   22         return
   23       }
   24       if (req.body.paymentMode === 'wallet') {
   25         const wallet = await WalletModel.findOne({ where: { UserId: req.body.UserId } })
   26         if ((wallet != null) && wallet.balance < 49) {
   27           res.status(400).json({ status: 'error', error: 'Insuffienct funds in Wallet' })
   28           return
   29         } else {
   30           await WalletModel.decrement({ balance: 49 }, { where: { UserId: req.body.UserId } })
   31         }
   32       }
   33
   34       if (req.body.paymentMode === 'card') {
>  35         const card = await CardModel.findOne({ where: { id: req.body.paymentId, UserId: req.body.UserId } })
   36         if ((card == null) || card.expYear < new Date().getFullYear() || (card.expYear === new Date().getFullYear() && card.expMonth - 1 < new Date().getMonth())) {
   37           res.status(400).json({ status: 'error', error: 'Invalid Card' })
   38           return
   39         }
   40       }
   41
   42       try {
   43         const updatedUser = await user.update({ role: security.roles.deluxe, deluxeToken: security.deluxeToken(user.email) })
   44         challengeUtils.solveIf(challenges.freeDeluxeChallenge, () => {
   45           return security.verify(utils.jwtFrom(req)) && req.body.paymentMode !== 'wallet' && req.body.paymentMode !== 'card'
   46         })
   47         const userWithStatus = utils.queryResultToJson(updatedUser)
   48         const updatedToken = security.authorize(userWithStatus)
   49         security.authenticatedUsers.put(updatedToken, userWithStatus)
   50         res.status(200).json({ status: 'success', data: { confirmation: 'Congratulations! You are now a deluxe member!', token: updatedToken } })
```

**Nguồn dữ liệu**

- Route: `POST /rest/deluxe-membership` (server.ts:667).
- `req.body.paymentId`: body do client gửi, không bị ghi đè; body JSON có thể mang mảng hoặc object ([C2](#c2)).
- `req.body.UserId`: do middleware gán. `security.appendUserId()` gán đè `req.body.UserId` = id của người dùng tra theo token ([C1](#c1)).

**Kiểm tra / làm sạch**

- Không có kiểm tra kiểu cho `paymentId`.
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #57 · nosql_injection · routes/likeProductReviews.ts:25

Rule `node_nosqli_injection`, Semgrep báo dòng 25. Nguồn: `eval/data/semgrep_juice_shop.json`, index 57.

`routes/likeProductReviews.ts` dòng 10-40

```ts
   10 import * as security from '../lib/insecurity'
   11 import { type Review } from '../data/types'
   12 import * as db from '../data/mongodb'
   13
   14 const sleep = async (ms: number) => await new Promise(resolve => setTimeout(resolve, ms))
   15
   16 export function likeProductReviews () {
   17   return async (req: Request, res: Response, next: NextFunction) => {
   18     const id = req.body.id
   19     const user = security.authenticatedUsers.from(req)
   20     if (!user) {
   21       return res.status(401).json({ error: 'Unauthorized' })
   22     }
   23
   24     try {
>  25       const review = await db.reviewsCollection.findOne({ _id: id })
   26       if (!review) {
   27         return res.status(404).json({ error: 'Not found' })
   28       }
   29
   30       const likedBy = review.likedBy
   31       if (likedBy.includes(user.data.email)) {
   32         return res.status(403).json({ error: 'Not allowed' })
   33       }
   34
   35       await db.reviewsCollection.update(
   36         { _id: id },
   37         { $inc: { likesCount: 1 } }
   38       )
   39
   40       // Artificial wait for timing attack challenge
```

**Nguồn dữ liệu**

- Route: `POST /rest/products/reviews` (server.ts:673).
- `id = req.body.id` (dòng 18): body do client gửi; body JSON có thể mang mảng hoặc object ([C2](#c2)).

**Kiểm tra / làm sạch**

- Middleware `isAuthorized()`; handler trả 401 nếu không có người dùng (dòng 19-22).
- Không có kiểm tra kiểu hay định dạng cho `id`.
- `id` được dùng làm `_id` trong `findOne` của MarsDB.

## #58 · nosql_injection · routes/likeProductReviews.ts:43

Rule `node_nosqli_injection`, Semgrep báo dòng 43. Nguồn: `eval/data/semgrep_juice_shop.json`, index 58.

`routes/likeProductReviews.ts` dòng 28-58

```ts
   28       }
   29
   30       const likedBy = review.likedBy
   31       if (likedBy.includes(user.data.email)) {
   32         return res.status(403).json({ error: 'Not allowed' })
   33       }
   34
   35       await db.reviewsCollection.update(
   36         { _id: id },
   37         { $inc: { likesCount: 1 } }
   38       )
   39
   40       // Artificial wait for timing attack challenge
   41       await sleep(150)
   42       try {
>  43         const updatedReview: Review = await db.reviewsCollection.findOne({ _id: id })
   44         const updatedLikedBy = updatedReview.likedBy
   45         updatedLikedBy.push(user.data.email)
   46
   47         const count = updatedLikedBy.filter(email => email === user.data.email).length
   48         challengeUtils.solveIf(challenges.timingAttackChallenge, () => count > 2)
   49
   50         const result = await db.reviewsCollection.update(
   51           { _id: id },
   52           { $set: { likedBy: updatedLikedBy } }
   53         )
   54         res.json(result)
   55       } catch (err) {
   56         res.status(500).json(err)
   57       }
   58     } catch (err) {
```

**Nguồn dữ liệu**

- Route: `POST /rest/products/reviews` (server.ts:673).
- `id = req.body.id` (dòng 18), cùng biến với finding #57.

**Kiểm tra / làm sạch**

- Trước dòng này, `findOne({ _id: id })` (dòng 25) phải trả về một review và email người dùng chưa có trong `likedBy` (dòng 26-33).
- Không có kiểm tra kiểu hay định dạng cho `id`.
- `id` được dùng làm `_id` trong `findOne` của MarsDB.

## #60 · sql_injection · routes/login.ts:34

Rule `express-sequelize-injection`, Semgrep báo dòng 34. Nguồn: `eval/data/semgrep_juice_shop.json`, index 60.

`routes/login.ts` dòng 19-49

```ts
   19   function afterLogin (user: User, res: Response, next: NextFunction) {
   20     verifyPostLoginChallenges(user) // vuln-code-snippet hide-line
   21     BasketModel.findOrCreate({ where: { UserId: user.id } })
   22       .then(([basket]: [BasketModel, boolean]) => {
   23         const authenticatedUser = { data: user, bid: basket.id } // keep track of original basket
   24         const token = security.authorize(authenticatedUser)
   25         security.authenticatedUsers.put(token, authenticatedUser)
   26         res.json({ authentication: { token, bid: basket.id, umail: user.email } })
   27       }).catch((error: Error) => {
   28         next(error)
   29       })
   30   }
   31
   32   return (req: Request, res: Response, next: NextFunction) => {
   33     verifyPreLoginChallenges(req) // vuln-code-snippet hide-line
>  34     models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email || ''}' AND password = '${security.hash(req.body.password || '')}' AND deletedAt IS NULL`, { model: UserModel, plain: true }) // vuln-code-snippet vuln-line loginAdminChallenge loginBenderChallenge loginJimChallenge
   35       .then((authenticatedUser) => { // vuln-code-snippet neutral-line loginAdminChallenge loginBenderChallenge loginJimChallenge
   36         const user = utils.queryResultToJson(authenticatedUser)
   37         if (user.data?.id && user.data.totpSecret !== '') {
   38           res.status(401).json({
   39             status: 'totp_token_required',
   40             data: {
   41               tmpToken: security.authorize({
   42                 userId: user.data.id,
   43                 type: 'password_valid_needs_second_factor_token'
   44               })
   45             }
   46           })
   47         } else if (user.data?.id) {
   48           afterLogin(user.data, res, next)
   49         } else {
```

**Nguồn dữ liệu**

- Route: `POST /rest/user/login` (server.ts:633).
- `req.body.email`, `req.body.password`: body do client gửi.

**Kiểm tra / làm sạch**

- Route không gắn `isAuthorized` hay `appendUserId`.
- `password` đi qua `security.hash` (MD5, chuỗi hex) trước khi ghép vào câu lệnh ([C4](#c4)).
- `email` được ghép trực tiếp bằng template string; handler không kiểm tra hay làm sạch.
- `verifyPreLoginChallenges` chỉ so sánh để ghi nhận challenge, không chặn request.
- Sink: `sequelize.query` với chuỗi SQL (SQLite).

## #61 · nosql_injection · routes/order.ts:35

Rule `node_nosqli_injection`, Semgrep báo dòng 35. Nguồn: `eval/data/semgrep_juice_shop.json`, index 61.

`routes/order.ts` dòng 20-50

```ts
   20 import * as utils from '../lib/utils'
   21 import * as db from '../data/mongodb'
   22
   23 interface Product {
   24   quantity: number
   25   id?: number
   26   name: string
   27   price: number
   28   total: number
   29   bonus: number
   30 }
   31
   32 export function placeOrder () {
   33   return (req: Request, res: Response, next: NextFunction) => {
   34     const id = req.params.id
>  35     BasketModel.findOne({ where: { id }, include: [{ model: ProductModel, paranoid: false, as: 'Products' }] })
   36       .then(async (basket: BasketModel | null) => {
   37         if (basket != null) {
   38           const customer = security.authenticatedUsers.from(req)
   39           const email = customer ? customer.data ? customer.data.email : '' : ''
   40           const orderId = security.hash(email).slice(0, 4) + '-' + utils.randomHexString(16)
   41           const pdfFile = `order_${orderId}.pdf`
   42           const { default: PDFDocument } = await import('pdfkit')
   43           const doc = new PDFDocument()
   44           const date = new Date().toJSON().slice(0, 10)
   45           const fileWriter = doc.pipe(fs.createWriteStream(path.join('ftp/', pdfFile)))
   46
   47           fileWriter.on('finish', () => {
   48             void (async () => {
   49               try {
   50                 void basket.update({ coupon: null })
```

**Nguồn dữ liệu**

- Route: `POST /rest/basket/:id/checkout` (server.ts:641).
- `req.params.id`: đoạn URL do client gửi.

**Kiểm tra / làm sạch**

- Middleware `isAuthorized()` và `appendUserId()` trên `/rest/basket` (server.ts:386).
- Không có kiểm tra kiểu hay định dạng cho `id`.
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #62 · nosql_injection · routes/order.ts:125

Rule `node_nosqli_injection`, Semgrep báo dòng 125. Nguồn: `eval/data/semgrep_juice_shop.json`, index 62.

`routes/order.ts` dòng 110-140

```ts
  110           doc.moveDown()
  111           const discount = calculateApplicableDiscount(basket, req) ?? 0
  112           let discountAmount = '0'
  113           if (discount > 0) {
  114             discountAmount = (totalPrice * (discount / 100)).toFixed(2)
  115             doc.text(discount + '% discount from coupon: -' + discountAmount + '¤')
  116             doc.moveDown()
  117             totalPrice -= parseFloat(discountAmount)
  118           }
  119           const deliveryMethod = {
  120             deluxePrice: 0,
  121             price: 0,
  122             eta: 5
  123           }
  124           if (req.body.orderDetails?.deliveryMethodId) {
> 125             const deliveryMethodFromModel = await DeliveryModel.findOne({ where: { id: req.body.orderDetails.deliveryMethodId } })
  126             if (deliveryMethodFromModel != null) {
  127               deliveryMethod.deluxePrice = deliveryMethodFromModel.deluxePrice
  128               deliveryMethod.price = deliveryMethodFromModel.price
  129               deliveryMethod.eta = deliveryMethodFromModel.eta
  130             }
  131           }
  132           const deliveryAmount = security.isDeluxe(req) ? deliveryMethod.deluxePrice : deliveryMethod.price
  133           totalPrice += deliveryAmount
  134           doc.text(`${req.__('Delivery Price')}: ${deliveryAmount.toFixed(2)}¤`)
  135           doc.moveDown()
  136           doc.font('Helvetica-Bold').fontSize(20).text(`${req.__('Total Price')}: ${totalPrice.toFixed(2)}¤`)
  137           doc.moveDown()
  138           doc.font('Helvetica-Bold').fontSize(15).text(`${req.__('Bonus Points Earned')}: ${totalPoints}`)
  139           doc.font('Times-Roman').fontSize(15).text(`(${req.__('The bonus points from this order will be added 1:1 to your wallet ¤-fund for future purchases!')}`)
  140           doc.moveDown()
```

**Nguồn dữ liệu**

- Route: `POST /rest/basket/:id/checkout` (server.ts:641).
- `req.body.orderDetails.deliveryMethodId`: body do client gửi; body JSON có thể mang mảng hoặc object ([C2](#c2)).

**Kiểm tra / làm sạch**

- Chỉ kiểm tra giá trị truthy (dòng 124). Không kiểm tra kiểu.
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #63 · nosql_injection · routes/order.ts:148

Rule `node_nosqli_injection`, Semgrep báo dòng 148. Nguồn: `eval/data/semgrep_juice_shop.json`, index 63.

`routes/order.ts` dòng 133-163

```ts
  133           totalPrice += deliveryAmount
  134           doc.text(`${req.__('Delivery Price')}: ${deliveryAmount.toFixed(2)}¤`)
  135           doc.moveDown()
  136           doc.font('Helvetica-Bold').fontSize(20).text(`${req.__('Total Price')}: ${totalPrice.toFixed(2)}¤`)
  137           doc.moveDown()
  138           doc.font('Helvetica-Bold').fontSize(15).text(`${req.__('Bonus Points Earned')}: ${totalPoints}`)
  139           doc.font('Times-Roman').fontSize(15).text(`(${req.__('The bonus points from this order will be added 1:1 to your wallet ¤-fund for future purchases!')}`)
  140           doc.moveDown()
  141           doc.moveDown()
  142           doc.font('Times-Roman').fontSize(15).text(req.__('Thank you for your order!'))
  143
  144           challengeUtils.solveIf(challenges.negativeOrderChallenge, () => { return totalPrice < 0 })
  145
  146           if (req.body.UserId) {
  147             if (req.body.orderDetails && req.body.orderDetails.paymentId === 'wallet') {
> 148               const wallet = await WalletModel.findOne({ where: { UserId: req.body.UserId } })
  149               if ((wallet != null) && wallet.balance >= totalPrice) {
  150                 await WalletModel.decrement({ balance: totalPrice }, { where: { UserId: req.body.UserId } })
  151               } else {
  152                 next(new Error('Insufficient wallet balance.'))
  153                 return
  154               }
  155             }
  156             try {
  157               await WalletModel.increment({ balance: totalPoints }, { where: { UserId: req.body.UserId } })
  158             } catch (error: unknown) {
  159               next(error)
  160               return
  161             }
  162           }
  163
```

**Nguồn dữ liệu**

- Route: `POST /rest/basket/:id/checkout` (server.ts:641).
- `req.body.UserId`: do middleware gán. `security.appendUserId()` gán đè `req.body.UserId` = id của người dùng tra theo token ([C1](#c1)).

**Kiểm tra / làm sạch**

- Nhánh này chạy khi `req.body.orderDetails.paymentId === 'wallet'` (dòng 147).
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #64 · nosql_injection · routes/passkey.ts:140

Rule `node_nosqli_injection`, Semgrep báo dòng 140. Nguồn: `eval/data/semgrep_juice_shop.json`, index 64.

`routes/passkey.ts` dòng 125-155

```ts
  125     expectedOrigin: origin,
  126     expectedRPID: rpID,
  127     requireUserVerification: false,
  128     supportedAlgorithmIDs
  129   })
  130   if (!verification.verified || !verification.registrationInfo) {
  131     res.status(400).json({ error: 'not verified' })
  132     return
  133   }
  134
  135   const { credential, aaguid } = verification.registrationInfo
  136   const credentialID = credential.id
  137   const publicKey = isoBase64URL.fromBuffer(credential.publicKey)
  138   const transports = (attestation.response?.transports ?? []).join(',')
  139
> 140   const existing = await PasskeyModel.findOne({ where: { credentialID } }) // vuln-code-snippet neutral-line passkeyCredentialOverwriteChallenge
  141   if (existing) { // vuln-code-snippet neutral-line passkeyCredentialOverwriteChallenge
  142     existing.publicKey = publicKey // vuln-code-snippet vuln-line passkeyCredentialOverwriteChallenge
  143     existing.counter = credential.counter // vuln-code-snippet neutral-line passkeyCredentialOverwriteChallenge
  144     existing.transports = transports // vuln-code-snippet neutral-line passkeyCredentialOverwriteChallenge
  145     existing.aaguid = aaguid // vuln-code-snippet neutral-line passkeyCredentialOverwriteChallenge
  146     await existing.save() // vuln-code-snippet neutral-line passkeyCredentialOverwriteChallenge
  147   } else {
  148     await PasskeyModel.create({ UserId: user.id, credentialID, publicKey, counter: credential.counter, transports, aaguid })
  149   }
  150
  151   res.json({ verified: true })
  152 }
  153 // vuln-code-snippet end passkeyCredentialOverwriteChallenge
  154
  155 /**
```

**Nguồn dữ liệu**

- Route: `POST /rest/passkey/register-verify` (server.ts:508).
- `credentialID = credential.id` (dòng 136), lấy từ `verification.registrationInfo`.
- `verification` là kết quả của `verifyRegistrationResponse` trên `req.body.attestation` do client gửi (dòng 107, 122-129).

**Kiểm tra / làm sạch**

- Middleware `isAuthorized()`; `regToken` được `verifyCeremonyToken` kiểm và `userId` phải khớp (dòng 111-115).
- Dòng 130: từ chối nếu `verifyRegistrationResponse` (thư viện `@simplewebauthn/server`) không xác minh được.
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #65 · nosql_injection · routes/passkey.ts:190

Rule `node_nosqli_injection`, Semgrep báo dòng 190. Nguồn: `eval/data/semgrep_juice_shop.json`, index 65.

`routes/passkey.ts` dòng 175-205

```ts
  175
  176 // vuln-code-snippet start passkeySignatureChallenge
  177 /**
  178  * Verify a passkey assertion and sign the user in.
  179  */
  180 export async function loginVerify (req: Request, res: Response) {
  181   const { assertion, authToken } = req.body
  182   const { rpID, origin } = relyingParty(req)
  183
  184   const decoded = verifyCeremonyToken(authToken, 'passkey_auth')
  185   if (!decoded || typeof assertion?.id !== 'string') {
  186     res.status(401).send()
  187     return
  188   }
  189
> 190   const passkey = await PasskeyModel.findOne({ where: { credentialID: assertion.id } })
  191   if (!passkey) {
  192     res.status(401).send(res.__('No account found for this passkey.'))
  193     return
  194   }
  195
  196   const verification = await verifyAuthenticationResponse({
  197     response: assertion,
  198     expectedChallenge: decoded.challenge,
  199     expectedOrigin: origin,
  200     expectedRPID: rpID,
  201     requireUserVerification: false,
  202     credential: {
  203       id: passkey.credentialID,
  204       publicKey: isoBase64URL.toBuffer(passkey.publicKey),
  205       counter: passkey.counter,
```

**Nguồn dữ liệu**

- Route: `POST /rest/passkey/login-verify` (server.ts:510).
- `assertion.id`: từ `req.body.assertion` do client gửi.

**Kiểm tra / làm sạch**

- Route không gắn `isAuthorized` hay `appendUserId`.
- Dòng 184-185: `authToken` phải qua `verifyCeremonyToken`; `typeof assertion?.id !== 'string'` thì trả 401.
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #66 · nosql_injection · routes/payment.ts:41

Rule `node_nosqli_injection`, Semgrep báo dòng 41. Nguồn: `eval/data/semgrep_juice_shop.json`, index 66.

`routes/payment.ts` dòng 26-56

```ts
   26         fullName: card.fullName,
   27         cardNum: '',
   28         expMonth: card.expMonth,
   29         expYear: card.expYear
   30       }
   31       const cardNumber = String(card.cardNum)
   32       displayableCard.cardNum = '*'.repeat(12) + cardNumber.substring(cardNumber.length - 4)
   33       displayableCards.push(displayableCard)
   34     })
   35     res.status(200).json({ status: 'success', data: displayableCards })
   36   }
   37 }
   38
   39 export function getPaymentMethodById () {
   40   return async (req: Request, res: Response, next: NextFunction) => {
>  41     const card = await CardModel.findOne({ where: { id: req.params.id, UserId: req.body.UserId } })
   42     const displayableCard: displayCard = {
   43       UserId: 0,
   44       id: 0,
   45       fullName: '',
   46       cardNum: '',
   47       expMonth: 0,
   48       expYear: 0
   49     }
   50     if (card != null) {
   51       displayableCard.UserId = card.UserId
   52       displayableCard.id = card.id
   53       displayableCard.fullName = card.fullName
   54       displayableCard.expMonth = card.expMonth
   55       displayableCard.expYear = card.expYear
   56
```

**Nguồn dữ liệu**

- Route: `GET /api/Cards/:id` (server.ts:472).
- `req.params.id`: đoạn URL do client gửi.
- `req.body.UserId`: do middleware gán. `security.appendUserId()` gán đè `req.body.UserId` = id của người dùng tra theo token ([C1](#c1)).

**Kiểm tra / làm sạch**

- Không có kiểm tra kiểu hay định dạng cho `req.params.id`.
- Hai giá trị được đưa vào object `where` của Sequelize (SQLite).

## #69 · sql_injection · routes/search.ts:23

Rule `express-sequelize-injection`, Semgrep báo dòng 23. Nguồn: `eval/data/semgrep_juice_shop.json`, index 69.

`routes/search.ts` dòng 8-38

```ts
    8 import * as utils from '../lib/utils'
    9 import * as models from '../models/index'
   10 import { UserModel } from '../models/user'
   11 import { challenges } from '../data/datacache'
   12 import * as challengeUtils from '../lib/challengeUtils'
   13
   14 class ErrorWithParent extends Error {
   15   parent: Error | undefined
   16 }
   17
   18 // vuln-code-snippet start unionSqlInjectionChallenge dbSchemaChallenge
   19 export function searchProducts () {
   20   return (req: Request, res: Response, next: NextFunction) => {
   21     let criteria: any = req.query.q === 'undefined' ? '' : req.query.q ?? ''
   22     criteria = (criteria.length <= 200) ? criteria : criteria.substring(0, 200)
>  23     models.sequelize.query(`SELECT * FROM Products WHERE ((name LIKE '%${criteria}%' OR description LIKE '%${criteria}%') AND deletedAt IS NULL) ORDER BY name`) // vuln-code-snippet vuln-line unionSqlInjectionChallenge dbSchemaChallenge
   24       .then(([products]: any) => {
   25         const dataString = JSON.stringify(products)
   26         if (challengeUtils.notSolved(challenges.unionSqlInjectionChallenge)) { // vuln-code-snippet hide-start
   27           let solved = true
   28           UserModel.findAll().then(data => {
   29             const users = utils.queryResultToJson(data)
   30             if (users.data?.length) {
   31               for (let i = 0; i < users.data.length; i++) {
   32                 solved = solved && utils.containsOrEscaped(dataString, users.data[i].email) && dataString.includes(users.data[i].password)
   33                 if (!solved) {
   34                   break
   35                 }
   36               }
   37               if (solved) {
   38                 challengeUtils.solve(challenges.unionSqlInjectionChallenge)
```

**Nguồn dữ liệu**

- Route: `GET /rest/products/search` (server.ts:639).
- `criteria` lấy từ `req.query.q` (dòng 21): query string do client gửi.

**Kiểm tra / làm sạch**

- Route không gắn `isAuthorized` hay `appendUserId`.
- Dòng 21: chuỗi `'undefined'` hoặc thiếu thì thành `''`.
- Dòng 22: cắt còn tối đa 200 ký tự. Không escape, không tham số hóa trong handler.
- Sink: `sequelize.query` với chuỗi SQL (SQLite).

## #70 · nosql_injection · routes/showProductReviews.ts:31

Rule `node_nosqli_js_injection`, Semgrep báo dòng 31-48. Nguồn: `eval/data/semgrep_juice_shop.json`, index 70.

`routes/showProductReviews.ts` dòng 16-50

```ts
   16 // @ts-expect-error FIXME Type safety broken for global object
   17 global.sleep = (time: number) => {
   18   // Ensure that users don't accidentally dos their servers for too long
   19   if (time > 2000) {
   20     time = 2000
   21   }
   22   const stop = new Date().getTime()
   23   while (new Date().getTime() < stop + time) {
   24     ;
   25   }
   26 }
   27
   28 export function showProductReviews () {
   29   return (req: Request, res: Response, next: NextFunction) => {
   30     // Truncate id to avoid unintentional RCE
>  31     const id = !utils.isChallengeEnabled(challenges.noSqlCommandChallenge) ? Number(req.params.id) : utils.trunc(req.params.id, 40)
>  32
>  33     // Measure how long the query takes, to check if there was a nosql dos attack
>  34     const t0 = new Date().getTime()
>  35
>  36     db.reviewsCollection.find({ $where: 'this.product == ' + id }).then((reviews: Review[]) => {
>  37       const t1 = new Date().getTime()
>  38       challengeUtils.solveIf(challenges.noSqlCommandChallenge, () => { return (t1 - t0) > 2000 })
>  39       const user = security.authenticatedUsers.from(req)
>  40       for (let i = 0; i < reviews.length; i++) {
>  41         if (user === undefined || reviews[i].likedBy.includes(user.data.email)) {
>  42           reviews[i].liked = true
>  43         }
>  44       }
>  45       res.json(utils.queryResultToJson(reviews))
>  46     }, () => {
>  47       res.status(400).json({ error: 'Wrong Params' })
>  48     })
   49   }
   50 }
```

**Nguồn dữ liệu**

- Route: `GET /rest/products/:id/reviews` (server.ts:670).
- `req.params.id`: đoạn URL do client gửi.

**Kiểm tra / làm sạch**

- Route không gắn `isAuthorized` hay `appendUserId`.
- Dòng 31: nếu challenge `noSqlCommandChallenge` không bật thì `Number(req.params.id)`; nếu bật thì `utils.trunc(req.params.id, 40)` ([C5](#c5)).
- Challenge bật hay không phụ thuộc cấu hình và môi trường chạy (lib/utils.ts:221).
- Sink: chuỗi `$where` ghép bằng phép cộng, chạy trên MarsDB. `global.sleep` được định nghĩa ở dòng 17-26.

## #71 · nosql_injection · routes/trackOrder.ts:15

Rule `node_nosqli_js_injection`, Semgrep báo dòng 15-27. Nguồn: `eval/data/semgrep_juice_shop.json`, index 71.

`routes/trackOrder.ts` dòng 1-29

```ts
    1 /*
    2  * Copyright (c) 2014-2026 Bjoern Kimminich & the OWASP Juice Shop contributors.
    3  * SPDX-License-Identifier: MIT
    4  */
    5
    6 import * as utils from '../lib/utils'
    7 import * as challengeUtils from '../lib/challengeUtils'
    8 import { type Request, type Response } from 'express'
    9 import * as db from '../data/mongodb'
   10 import { challenges } from '../data/datacache'
   11
   12 export function trackOrder () {
   13   return (req: Request, res: Response) => {
   14     // Truncate id to avoid unintentional RCE
>  15     const id = !utils.isChallengeEnabled(challenges.reflectedXssChallenge) ? String(req.params.id).replace(/[^\w-]+/g, '') : utils.trunc(req.params.id, 60)
>  16
>  17     challengeUtils.solveIf(challenges.reflectedXssChallenge, () => { return id.includes('<iframe src="javascript:alert(`xss`)">') })
>  18     db.ordersCollection.find({ $where: `this.orderId === '${id}'` }).then((order: any) => {
>  19       const result = utils.queryResultToJson(order)
>  20       challengeUtils.solveIf(challenges.noSqlOrdersChallenge, () => { return result.data.length > 1 })
>  21       if (result.data[0] === undefined) {
>  22         result.data[0] = { orderId: id }
>  23       }
>  24       res.json(result)
>  25     }, () => {
>  26       res.status(400).json({ error: 'Wrong Param' })
>  27     })
   28   }
   29 }
```

**Nguồn dữ liệu**

- Route: `GET /rest/track-order/:id` (server.ts:654).
- `req.params.id`: đoạn URL do client gửi.

**Kiểm tra / làm sạch**

- Route không gắn `isAuthorized` hay `appendUserId`.
- Dòng 15: nếu challenge `reflectedXssChallenge` không bật thì xóa mọi ký tự ngoài `[A-Za-z0-9_-]`; nếu bật thì `utils.trunc(req.params.id, 60)` ([C5](#c5)).
- Challenge bật hay không phụ thuộc cấu hình và môi trường chạy (lib/utils.ts:221).
- Sink: chuỗi `$where` ghép bằng template string, chạy trên MarsDB.

## #72 · xss · routes/userProfile.ts:34

Rule `express_xss`, Semgrep báo dòng 34-104. Nguồn: `eval/data/semgrep_juice_shop.json`, index 72.

`routes/userProfile.ts` dòng 19-106

```ts
   19
   20 function favicon () {
   21   return utils.extractFilename(config.get('application.favicon'))
   22 }
   23
   24 export function getUserProfile () {
   25   return async (req: Request, res: Response, next: NextFunction) => {
   26     let template: string
   27     try {
   28       template = await fs.readFile('views/userProfile.pug', { encoding: 'utf-8' })
   29     } catch (err) {
   30       next(err)
   31       return
   32     }
   33
>  34     const loggedInUser = security.authenticatedUsers.get(req.cookies.token)
>  35     if (!loggedInUser) {
>  36       next(new Error('Blocked illegal activity by ' + req.socket.remoteAddress)); return
>  37     }
>  38
>  39     let user: UserModel | null
>  40     try {
>  41       user = await UserModel.findByPk(loggedInUser.data.id)
>  42     } catch (error) {
>  43       next(error)
>  44       return
>  45     }
>  46
>  47     if (!user) {
>  48       next(new Error('Blocked illegal activity by ' + req.socket.remoteAddress))
>  49       return
>  50     }
>  51
>  52     let username = user.username
>  53
>  54     const themeKey = config.get<string>('application.theme') as keyof typeof themes
>  55     const theme = themes[themeKey] || themes['bluegrey-lightgreen']
>  56
>  57     if (utils.isChallengeEnabled(challenges.usernameXssChallenge)) {
>  58       if (username?.match(/#{(.*)}/) !== null) {
>  59         req.app.locals.abused_ssti_bug = true
>  60         const code = username?.substring(2, username.length - 1)
>  61         try {
>  62           if (!code) {
>  63             throw new Error('Username is null')
>  64           }
>  65           username = eval(code) // eslint-disable-line no-eval
>  66         } catch (err) {
>  67           username = '\\' + username
>  68         }
>  69       } else {
>  70         username = '\\' + username
>  71       }
>  72       if (username) {
>  73         template = template.replace(/_username_/g, username)
>  74       }
>  75     } else {
>  76       template = template.replace(/_username_/g, '#{username}')
>  77     }
>  78     template = template.replace(/_emailHash_/g, security.hash(user?.email))
>  79     template = template.replace(/_title_/g, entities.encode(config.get<string>('application.name')))
>  80     template = template.replace(/_favicon_/g, favicon())
>  81     template = template.replace(/_bgColor_/g, theme.bgColor)
>  82     template = template.replace(/_textColor_/g, theme.textColor)
>  83     template = template.replace(/_navColor_/g, theme.navColor)
>  84     template = template.replace(/_primLight_/g, theme.primLight)
>  85     template = template.replace(/_primDark_/g, theme.primDark)
>  86     template = template.replace(/_logo_/g, utils.extractFilename(config.get('application.logo')))
>  87
>  88     try {
>  89       const pug = (await import('pug')).default
>  90       const fn = pug.compile(template)
>  91       const CSP = `img-src 'self' ${user?.profileImage}; script-src 'self' 'unsafe-eval'`
>  92
>  93       challengeUtils.solveIf(challenges.usernameXssChallenge, () => {
>  94         return username && user?.profileImage.match(/;[ ]*script-src(.)*'unsafe-inline'/g) !== null && username.includes('<script>alert(`xss`)</script>')
>  95       })
>  96
>  97       res.set({
>  98         'Content-Security-Policy': CSP
>  99       })
> 100
> 101       res.send(fn(user))
> 102     } catch (err) {
> 103       next(new Error('Blocked illegal activity by ' + req.socket.remoteAddress))
> 104     }
  105   }
  106 }
```

**Nguồn dữ liệu**

- Route: `GET /profile` (server.ts:704); giá trị được ghi qua `POST /profile` (server.ts:705, `req.body.username`, routes/updateUserProfile.ts).
- Trang trả về dựng từ `views/userProfile.pug`, `username` đọc từ database (dòng 41, 52).
- Kết quả được gửi bằng `res.send(fn(user))` (dòng 101).

**Kiểm tra / làm sạch**

- Xác thực bằng cookie `token` (dòng 34-37).
- Setter `username` của model User (models/user.ts:47-54): nếu challenge `persistedXssUserChallenge` bật thì `sanitizeLegacy`, nếu không thì `sanitizeSecure` ([C3](#c3)).
- Khi challenge `usernameXssChallenge` bật: `username` được thay thẳng vào mã nguồn template ở dòng 73 (có thêm `\` ở đầu, hoặc là kết quả `eval`, dòng 58-71).
- Khi không bật: template dùng `#{username}` (dòng 76), cú pháp nội suy có escape của Pug.
- Header CSP ở dòng 92: `script-src 'self' 'unsafe-eval'`, `img-src` có ghép `user.profileImage`.

## #73 · code_injection · routes/userProfile.ts:65

Rule `code-string-concat`, Semgrep báo dòng 65. Nguồn: `eval/data/semgrep_juice_shop.json`, index 73.

`routes/userProfile.ts` dòng 50-80

```ts
   50     }
   51
   52     let username = user.username
   53
   54     const themeKey = config.get<string>('application.theme') as keyof typeof themes
   55     const theme = themes[themeKey] || themes['bluegrey-lightgreen']
   56
   57     if (utils.isChallengeEnabled(challenges.usernameXssChallenge)) {
   58       if (username?.match(/#{(.*)}/) !== null) {
   59         req.app.locals.abused_ssti_bug = true
   60         const code = username?.substring(2, username.length - 1)
   61         try {
   62           if (!code) {
   63             throw new Error('Username is null')
   64           }
>  65           username = eval(code) // eslint-disable-line no-eval
   66         } catch (err) {
   67           username = '\\' + username
   68         }
   69       } else {
   70         username = '\\' + username
   71       }
   72       if (username) {
   73         template = template.replace(/_username_/g, username)
   74       }
   75     } else {
   76       template = template.replace(/_username_/g, '#{username}')
   77     }
   78     template = template.replace(/_emailHash_/g, security.hash(user?.email))
   79     template = template.replace(/_title_/g, entities.encode(config.get<string>('application.name')))
   80     template = template.replace(/_favicon_/g, favicon())
```

**Nguồn dữ liệu**

- Route: `GET /profile` (server.ts:704).
- `code = username.substring(2, username.length - 1)` (dòng 60); `username` đọc từ database (dòng 52).
- `username` do người dùng đặt qua `POST /profile` (`req.body.username`) hoặc khi tạo tài khoản.

**Kiểm tra / làm sạch**

- Xác thực bằng cookie `token` (dòng 34-37).
- Chỉ chạy khi challenge `usernameXssChallenge` bật (dòng 57) và `username` khớp `#{(.*)}` (dòng 58).
- Setter `username` (models/user.ts:47-54): `sanitizeLegacy` hoặc `sanitizeSecure` ([C3](#c3)). Cả hai xử lý HTML, không kiểm tra cú pháp JavaScript.
- Sink: `eval(code)` (dòng 65).

## #75 · nosql_injection · routes/wallet.ts:12

Rule `node_nosqli_injection`, Semgrep báo dòng 12. Nguồn: `eval/data/semgrep_juice_shop.json`, index 75.

`routes/wallet.ts` dòng 1-27

```ts
    1 /*
    2  * Copyright (c) 2014-2026 Bjoern Kimminich & the OWASP Juice Shop contributors.
    3  * SPDX-License-Identifier: MIT
    4  */
    5
    6 import { type Request, type Response, type NextFunction } from 'express'
    7 import { WalletModel } from '../models/wallet'
    8 import { CardModel } from '../models/card'
    9
   10 export function getWalletBalance () {
   11   return async (req: Request, res: Response, next: NextFunction) => {
>  12     const wallet = await WalletModel.findOne({ where: { UserId: req.body.UserId } })
   13     if (wallet != null) {
   14       res.status(200).json({ status: 'success', data: wallet.balance })
   15     } else {
   16       res.status(404).json({ status: 'error' })
   17     }
   18   }
   19 }
   20
   21 export function addWalletBalance () {
   22   return async (req: Request, res: Response, next: NextFunction) => {
   23     const cardId = req.body.paymentId
   24     const card = cardId ? await CardModel.findOne({ where: { id: cardId, UserId: req.body.UserId } }) : null
   25     if (card != null) {
   26       try {
   27         await WalletModel.increment({ balance: req.body.balance }, { where: { UserId: req.body.UserId } })
```

**Nguồn dữ liệu**

- Route: `GET /rest/wallet/balance` (server.ts:664).
- `req.body.UserId`: do middleware gán. `security.appendUserId()` gán đè `req.body.UserId` = id của người dùng tra theo token ([C1](#c1)).

**Kiểm tra / làm sạch**

- `appendUserId()` trả 401 nếu không tra được token.
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #76 · nosql_injection · routes/wallet.ts:24

Rule `node_nosqli_injection`, Semgrep báo dòng 24. Nguồn: `eval/data/semgrep_juice_shop.json`, index 76.

`routes/wallet.ts` dòng 9-36

```ts
    9
   10 export function getWalletBalance () {
   11   return async (req: Request, res: Response, next: NextFunction) => {
   12     const wallet = await WalletModel.findOne({ where: { UserId: req.body.UserId } })
   13     if (wallet != null) {
   14       res.status(200).json({ status: 'success', data: wallet.balance })
   15     } else {
   16       res.status(404).json({ status: 'error' })
   17     }
   18   }
   19 }
   20
   21 export function addWalletBalance () {
   22   return async (req: Request, res: Response, next: NextFunction) => {
   23     const cardId = req.body.paymentId
>  24     const card = cardId ? await CardModel.findOne({ where: { id: cardId, UserId: req.body.UserId } }) : null
   25     if (card != null) {
   26       try {
   27         await WalletModel.increment({ balance: req.body.balance }, { where: { UserId: req.body.UserId } })
   28         res.status(200).json({ status: 'success', data: req.body.balance })
   29       } catch {
   30         res.status(404).json({ status: 'error' })
   31       }
   32     } else {
   33       res.status(402).json({ status: 'error', message: 'Payment not accepted.' })
   34     }
   35   }
   36 }
```

**Nguồn dữ liệu**

- Route: `PUT /rest/wallet/balance` (server.ts:665).
- `cardId = req.body.paymentId` (dòng 23): body do client gửi; body JSON có thể mang mảng hoặc object ([C2](#c2)).
- `req.body.UserId`: do middleware gán. `security.appendUserId()` gán đè `req.body.UserId` = id của người dùng tra theo token ([C1](#c1)).

**Kiểm tra / làm sạch**

- Chỉ kiểm tra `cardId` truthy (dòng 24). Không kiểm tra kiểu.
- Giá trị được đưa vào object `where` của Sequelize (SQLite).

## #30 · xss · frontend/src/app/navbar/navbar.component.html:17

Rule `unquoted-attribute-var`, Semgrep báo dòng 17. Nguồn: `eval/data/semgrep_juice_shop_extra.json`, index 30.

`frontend/src/app/navbar/navbar.component.html` dòng 2-32

```ts
    2   ~ Copyright (c) 2014-2026 Bjoern Kimminich & the OWASP Juice Shop contributors.
    3   ~ SPDX-License-Identifier: MIT
    4 -->
    5
    6 <mat-toolbar color="primary" class="mat-elevation-z6 navbar-toolbar">
    7
    8   <mat-toolbar-row class="navbar-row">
    9
   10     <button (click)="onToggleSidenav()" mat-icon-button class="nav-square-button" aria-label="Open Sidenav"
   11       matTooltip="{{ 'SIDENAV_HINT' | translate }}" matTooltipPosition="below">
   12       <mat-icon>menu</mat-icon>
   13     </button>
   14
   15     <button mat-button routerLink="/search" class="buttons nav-home-button" aria-label="Back to homepage">
   16       <div id="homeButton">
>  17         <img [src]="logoSrc" class="logo" alt={{applicationName}}>
   18         <span class="hide-lt-sm app-name"> {{applicationName}} </span>
   19       </div>
   20     </button>
   21
   22     <div class="search-area">
   23       <div id="product-search-fixture"></div>
   24       <app-mat-search-bar #searchControl id="searchQuery" (onEnter)="search(searchControl.value)"
   25       aria-label="Click to search"></app-mat-search-bar>
   26     </div>
   27
   28     <div class="navbar-actions">
   29       <button [matMenuTriggerFor]="userMenu" mat-button class="buttons hide-lt-md nav-button nav-account-button"
   30         aria-label="Show/hide account menu" id="navbarAccount">
   31         <mat-icon>
   32           account_circle
```

**Nguồn dữ liệu**

- `applicationName`: mặc định `'OWASP Juice Shop'`, bị ghi đè bằng `config.application.name` lấy từ API cấu hình (navbar.component.ts:131-137).
- Giá trị đến từ file cấu hình của server.

**Kiểm tra / làm sạch**

- Component không kiểm tra hay làm sạch giá trị.
- Template Angular: `alt={{...}}` là property binding, Angular đặt giá trị vào thuộc tính của DOM, không ghép chuỗi HTML.
- Semgrep báo vì thuộc tính không có dấu nháy.

## #33 · xss · frontend/src/app/purchase-basket/purchase-basket.component.html:16

Rule `unquoted-attribute-var`, Semgrep báo dòng 16. Nguồn: `eval/data/semgrep_juice_shop_extra.json`, index 33.

`frontend/src/app/purchase-basket/purchase-basket.component.html` dòng 1-31

```ts
    1 <!--
    2   ~ Copyright (c) 2014-2026 Bjoern Kimminich & the OWASP Juice Shop contributors.
    3   ~ SPDX-License-Identifier: MIT
    4 -->
    5
    6
    7 <h1>
    8   {{"TITLE_BASKET" | translate}}
    9   <small>{{userEmail}}</small>
   10 </h1>
   11 <mat-table [dataSource]="dataSource">
   12   <ng-container matColumnDef="image">
   13     <mat-header-cell *matHeaderCellDef class="header-hidden"></mat-header-cell>
   14     <mat-cell *matCellDef="let element" class="content-align">
   15       <app-product-image [alternateImages]="element.alternateImages">
>  16         <img [src]="'assets/public/images/products/'+element.image" alt={{element.name}}
   17           class="img-responsive img-thumbnail">
   18       </app-product-image>
   19       </mat-cell>
   20       <mat-footer-cell *matFooterCellDef class="content-align"></mat-footer-cell>
   21     </ng-container>
   22
   23     <ng-container matColumnDef="product">
   24       <mat-header-cell *matHeaderCellDef class="header-hidden"></mat-header-cell>
   25       <mat-cell *matCellDef="let element" class="cell-initial-font"> {{element.name}}</mat-cell>
   26       <mat-footer-cell *matFooterCellDef></mat-footer-cell>
   27     </ng-container>
   28
   29     <ng-container matColumnDef="quantity">
   30       <mat-header-cell *matHeaderCellDef class="header-hidden"></mat-header-cell>
   31       <mat-cell *matCellDef="let element" class="content-align">
```

**Nguồn dữ liệu**

- `element.name`: tên sản phẩm trong giỏ, lấy từ `basket.Products` hoặc API sản phẩm (purchase-basket.component.ts:89, 123).
- Sản phẩm tạo được qua `POST /api/Products` (cần đăng nhập, server.ts:399); route `PUT /api/Products/:id` không có `isAuthorized` (server.ts:400).

**Kiểm tra / làm sạch**

- Model Product: `name` không có setter làm sạch; chỉ `description` có (models/product.ts:50-60).
- Template Angular: `alt={{...}}` là property binding, Angular đặt giá trị vào thuộc tính của DOM, không ghép chuỗi HTML.
- Semgrep báo vì thuộc tính không có dấu nháy.

## #78 · xss · routes/videoHandler.ts:71

Rule `unknown-value-with-script-tag`, Semgrep báo dòng 71. Nguồn: `eval/data/semgrep_juice_shop_extra.json`, index 78.

`routes/videoHandler.ts` dòng 56-86

```ts
   56
   57       challengeUtils.solveIf(challenges.videoXssChallenge, () => { return subs.includes('</script><script>alert(`xss`)</script>') })
   58
   59       const themeKey = config.get<string>('application.theme') as keyof typeof themes
   60       const theme = themes[themeKey] || themes['bluegrey-lightgreen']
   61       template = template.replace(/_title_/g, entities.encode(config.get<string>('application.name')))
   62       template = template.replace(/_favicon_/g, favicon())
   63       template = template.replace(/_bgColor_/g, theme.bgColor)
   64       template = template.replace(/_textColor_/g, theme.textColor)
   65       template = template.replace(/_navColor_/g, theme.navColor)
   66       template = template.replace(/_primLight_/g, theme.primLight)
   67       template = template.replace(/_primDark_/g, theme.primDark)
   68       const pug = (await import('pug')).default
   69       const fn = pug.compile(template)
   70       let compiledTemplate = fn()
>  71       compiledTemplate = compiledTemplate.replace('<script id="subtitle"></script>', '<script id="subtitle" type="text/vtt" data-label="English" data-lang="en">' + subs + '</script>')
   72       res.send(compiledTemplate)
   73     })
   74   }
   75   function favicon () {
   76     return utils.extractFilename(config.get('application.favicon'))
   77   }
   78 }
   79
   80 function getSubsFromFile () {
   81   const subtitles = config.get<string>('application.promotion.subtitles') ?? 'owasp_promo.vtt'
   82   const data = fs.readFileSync('frontend/dist/frontend/assets/public/videos/' + subtitles, 'utf8')
   83   return data.toString()
   84 }
   85
   86 function videoPath () {
```

**Nguồn dữ liệu**

- Route: `GET /promotion` (server.ts:700).
- `subs`: nội dung file phụ đề đọc từ đĩa (`getSubsFromFile`, dòng 80-83).
- Tên file lấy từ cấu hình `application.promotion.subtitles`, mặc định `owasp_promo.vtt`.

**Kiểm tra / làm sạch**

- Route không gắn `isAuthorized` hay `appendUserId`.
- `subs` được nối thẳng vào giữa thẻ `<script type="text/vtt">`, không escape hay làm sạch (dòng 71).
- Handler không lấy dữ liệu nào từ request.

## #93 · xss · views/dataErasureForm.hbs:38

Rule `unquoted-attribute-var`, Semgrep báo dòng 38. Nguồn: `eval/data/semgrep_juice_shop_extra.json`, index 93.

`views/dataErasureForm.hbs` dòng 23-52

```ts
   23       <img src="./assets/public/images/{{_logo_}}" alt="" style="max-height: 50px; width: auto;">
   24       <span>{{_title_}}</span>
   25     </a>
   26     <div class="max"></div>
   27   </nav>
   28 </header>
   29 <div class="main-content">
   30     <div class="formBlock">
   31         <h4>Data Erasure Request (Art. 17 GDPR)</h4>
   32         <p>We take data security, customer privacy, and legal compliance very serious. In accordance with GDPR we allow
   33             you to request complete erasure of your account and any associated data.</p>
   34         <h5>Request Data Erasure</h5>
   35         <form action="/dataerasure" method="POST">
   36             <div class="form-field">
   37                 <label for="email">Confirm Email Address</label>
>  38                 <input type="email" required placeholder={{userEmail}} name="email" id="email">
   39             </div>
   40             <div class="form-field">
   41                 <label for="securityAnswer">Answer</label>
   42                 <input type="text" required placeholder="{{securityQuestion}}" id="securityAnswer"
   43                     name="securityAnswer">
   44             </div>
   45             <div class="deleteButton">
   46             <button type="submit">
   47                 <span class="cross">&times;</span>
   48             Delete User Data</button>
   49             </div>
   50         </form>
   51     </div>
   52 </div>
```

**Nguồn dữ liệu**

- Trang `GET /dataerasure` render `views/dataErasureForm.hbs` (view engine hbs).
- `userEmail` = `loggedInUser.data.email` (routes/dataErasure.ts:31, 51); người dùng đặt khi đăng ký.

**Kiểm tra / làm sạch**

- Dòng 38: `placeholder={{userEmail}}` không có dấu nháy. `{{ }}` của Handlebars escape HTML; dấu cách không nằm trong các ký tự được escape.
- Setter `email` của model User (models/user.ts:59-68): `sanitizeSecure` ([C3](#c3)), trừ khi challenge `persistedXssUserChallenge` đang bật.
- `POST /api/Users` `trim()` email (server.ts:439-450).
