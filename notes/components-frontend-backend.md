# Components: Frontend và Backend

Học ngày 30–31/12/2026. Thuộc nhánh **Architecture Document → Components → Frontend** (và Backend) trong sơ đồ Xmind.

> **Cách đọc ghi chú này.** Mỗi mục có dòng "Nguồn" trỏ tới tài liệu chính thống (c4model.com, react.dev, TanStack, Martin Fowler, Microsoft Learn, Express, Spring). Phần nào là **tự tổng hợp hoặc kiến thức chung** thì được đánh dấu *(tự tổng hợp)*. Lưu ý: tôi đọc nội dung các trang này qua kết quả tìm kiếm tóm tắt, chưa mở từng trang đọc toàn văn, nên bạn hãy mở link để đối chiếu trước khi trích dẫn vào báo cáo.

---

## 1. Component trong C4

### 1.1 Định nghĩa và phạm vi

- Theo c4model.com, component là **một nhóm chức năng liên quan, được đóng gói sau một giao diện (interface) rõ ràng**.
- Component là khái niệm **logic trong code**, không phải đơn vị triển khai: nó nằm *bên trong* một container.
- Sơ đồ Component (C4 level 3):
  - **Phạm vi:** đúng **một container**.
  - **Phần tử chính:** các component trong container đó.
  - **Phần tử phụ:** các container khác trong cùng hệ thống, cộng với người dùng và hệ thống ngoài được nối trực tiếp tới các component này.

Nguồn: [C4: Component diagram](https://c4model.com/diagrams/component), [C4: Component (abstraction)](https://c4model.com/abstractions/component).

### 1.2 Quy tắc ký hiệu

C4 **không áp đặt ký hiệu**, nhưng đặt quy tắc chung (c4model.com, trang Notation):

- Mỗi sơ đồ có **tiêu đề** nêu loại và phạm vi (ví dụ "Component diagram cho Backend API của LMS").
- Có **chú giải (legend)** giải thích ký hiệu.
- Mỗi phần tử ghi **loại** và **mô tả ngắn**.
- Container và component phải ghi **công nghệ**.

Nguồn: [C4: Notation](https://c4model.com/diagrams/notation).

### 1.3 Khi nào nên vẽ

Theo hướng dẫn của Visual Paradigm về C4, chỉ vẽ cho container **phức tạp hoặc quan trọng**; CRUD đơn giản thường không cần *(đây là nguồn thương mại, không phải trang chính thức của C4)*: [Visual Paradigm: Container vs Component](https://s.visual-paradigm.com/guide/comprehensive-guide-c4-container-vs-component-diagrams/).

### 1.4 Frontend và Backend là hai sơ đồ riêng

Vì sơ đồ Component chỉ phủ **một container**, nhánh "Components" trong Xmind tách ra:

- **Components → Frontend**: mở container Frontend (SPA).
- **Components → Backend**: mở container Backend API.

```mermaid
flowchart LR
    U["Người dùng"] --> FE["Container: Frontend (SPA)"]
    FE -->|"JSON / HTTPS"| BE["Container: Backend API"]
    BE --> DB[("Container: Database")]
```

Hai ô `FE` và `BE` chính là hai container sẽ được "phóng to" ở mục 2 và 3.

---

## 2. Components của Frontend

### 2.1 Các thành phần thường gặp *(tự tổng hợp từ các nguồn bên dưới)*

| Thành phần | Vai trò | Không nên làm |
|---|---|---|
| **Page / View** | Một màn hình ứng với một route; ghép các component | Chứa chi tiết gọi HTTP |
| **UI component** | Khối giao diện tái sử dụng (Button, Card, Modal) | Biết về API hay nghiệp vụ |
| **Hook / Controller** | Gom logic: lấy dữ liệu, giữ state, xử lý sự kiện | Vẽ giao diện |
| **State** | Dữ liệu thay đổi theo thời gian (cục bộ hoặc dùng chung) | Nhân bản cùng một dữ liệu ở nhiều nơi |
| **Service / API client** | Gọi backend: base URL, gắn token, bắt lỗi chung | Biết gì về giao diện |
| **Router** | Ánh xạ URL → page, chặn route cần đăng nhập | |
| **Auth** | Lưu và làm mới token, quyết định ai vào trang nào | |

Với C4, mỗi ô trên là một component, ghi công nghệ (ví dụ "React component", "Axios client").

### 2.2 Lifting state up và nguồn dữ liệu duy nhất (react.dev)

Tài liệu React nêu:

- Khi hai component cần thay đổi cùng nhau, **chuyển state lên component cha gần nhất** rồi truyền xuống bằng props. Kỹ thuật này gọi là *lifting state up*.
- Với mỗi mẩu state, **chỉ một component sở hữu nó** (*single source of truth*).
- Nhược điểm: nếu nâng quá cao sẽ gặp **prop drilling** (truyền props qua nhiều tầng không dùng đến). Lúc đó dùng **Context**.

Nguồn: [React: Sharing State Between Components](https://react.dev/learn/sharing-state-between-components), [React: Managing State](https://react.dev/learn/managing-state).

Ví dụ LMS *(tự đặt)*: danh sách bài học đang mở nằm ở `CourseDetail`; hai con `LessonList` và `LessonPlayer` đọc và đổi nó qua props.

### 2.3 Context khi props quá sâu (react.dev)

- Context cho phép component cha cung cấp thông tin cho **mọi component bên dưới**, sâu bao nhiêu cũng được, không cần truyền props.
- Ba bước: **tạo context → đọc bằng `useContext` → cung cấp từ component cha**.
- Tài liệu khuyên **bắt đầu bằng props thường**, chỉ dùng context khi thật cần.
- Khi app lớn, kết hợp reducer và context để quản lý state phức tạp.

Nguồn: [React: Passing Data Deeply with Context](https://react.dev/learn/passing-data-deeply-with-context), [React: Scaling Up with Reducer and Context](https://react.dev/learn/scaling-up-with-reducer-and-context).

Ví dụ LMS *(tự đặt)*: `AuthContext` giữ người dùng đang đăng nhập, vì nhiều trang cần biết.

### 2.4 Effect chỉ để đồng bộ với hệ thống bên ngoài (react.dev)

- Effect dùng để **đồng bộ với hệ thống ngoài React** (mạng, DOM, timer...).
- **Không cần Effect** khi (1) biến đổi dữ liệu để render, hoặc (2) xử lý sự kiện người dùng. Giá trị suy ra được thì tính ngay trong lúc render.
- Logic sinh ra từ một hành động cụ thể của người dùng thì để trong **event handler**; logic sinh ra vì "component hiện trên màn hình" mới để trong Effect.

Nguồn: [React: You Might Not Need an Effect](https://react.dev/learn/you-might-not-need-an-effect), [React: useEffect](https://react.dev/reference/react/useEffect).

### 2.5 Custom hook để tái sử dụng logic (react.dev)

- Custom hook cho phép tạo hook riêng cho nhu cầu của app (lấy dữ liệu, theo dõi trạng thái mạng...). Càng nhiều hook tái sử dụng được thì càng ít phải tự viết Effect.
- Đây là chỗ đặt **lớp Hook/Controller** ở mục 2.1: `useCourses`, `useEnroll` *(tên tự đặt)*.

Nguồn: trang [React: Reusing Logic with Custom Hooks](https://react.dev/learn/reusing-logic-with-custom-hooks) *(tôi chỉ thấy phần giới thiệu ngắn qua [Escape Hatches](https://react.dev/learn/escape-hatches); cần đọc toàn văn)*.

### 2.6 Server state và client state (TanStack Query)

- TanStack Query tự mô tả là **thư viện cho server state**: quản lý các thao tác bất đồng bộ giữa server và client.
- Nó cung cấp cache, vòng đời, cách lấy/chia sẻ/làm mới/thay đổi dữ liệu server; dữ liệu cũ vẫn hiển thị trong khi nền đang làm mới; gộp các request trùng; dọn query không còn dùng.
- Thư viện **client state** (Redux, Zustand, Pinia...) là loại khác; chúng lưu được dữ liệu bất đồng bộ nhưng kém hiệu quả hơn.
- Sau khi chuyển phần async sang thư viện server state, phần client state toàn cục còn lại thường **rất nhỏ**.

Nguồn: [TanStack Query](https://tanstack.com/query/latest), [TanStack: Does React Query replace Redux...](https://tanstack.com/query/v3/docs/framework/react/guides/does-this-replace-client-state) *(trang bản v3, tên cũ React Query; API có thể khác bản mới)*.

| | Server state | Client state |
|---|---|---|
| Ví dụ LMS | Danh sách khoá học, tiến độ | Modal đang mở, tab đang chọn |
| Chủ sở hữu | Server | Trình duyệt |
| Công cụ gợi ý | Thư viện server state (TanStack Query) | `useState`, Context, Zustand, Redux |

### 2.7 Luồng phụ thuộc *(tự tổng hợp)*

```mermaid
flowchart LR
    Page["Page / View"] --> UI["UI components"]
    Page --> Hook["Hook / Controller"]
    Hook --> Store["Client state"]
    Hook --> Svc["API service"]
    Svc -->|"JSON / HTTPS"| API["Backend API"]
```

Ý chính: UI chỉ vẽ, hook điều phối, service gọi mạng. Khi có lỗi, biết ngay tìm ở lớp nào.

### 2.8 Cấu trúc thư mục *(tự tổng hợp, chưa có chuẩn chính thức)*

React không bắt buộc cấu trúc thư mục; các bài hướng dẫn cộng đồng thường nêu hai cách ([freeCodeCamp](https://www.freecodecamp.org/news/a-better-way-to-structure-react-projects/)):

- **Theo layer**: `components/`, `hooks/`, `services/`, `pages/`. Dễ hiểu lúc đầu; app lớn thì một tính năng nằm rải rác.
- **Theo feature**: mỗi tính năng có component, hook, service riêng; thường được khuyên khi app lớn.

```text
src/
  app/            # router, providers
  features/
    course/       # components, hooks, api, types
    enrollment/
  shared/         # UI dùng chung, tiện ích
```

### 2.9 Đọc thêm: module hoá app React theo pattern UI cũ

Martin Fowler có bài phân tích cách tách một app React thành các module bằng các pattern UI đã được thiết lập: [Modularizing React Applications with Established UI Patterns](https://martinfowler.com/articles/modularizing-react-apps.html) *(tôi chỉ thấy tiêu đề, chưa đọc nội dung; nên đọc để hiểu cách tách lớp presentation/domain/data ở frontend)*.

---

## 3. Components của Backend

### 3.1 Nền tảng: phân lớp Presentation – Domain – Data

Martin Fowler mô tả cách chia app thành **UI (presentation), logic nghiệp vụ (domain), truy cập dữ liệu (data)**, với **phụ thuộc đi từ trên xuống**. Ông cũng lưu ý cách này hợp với phạm vi nhỏ; app lớn cần các module tổ chức theo chiều khác.

Nguồn: [Fowler: Presentation Domain Data Layering](https://martinfowler.com/bliki/PresentationDomainDataLayering.html), [Fowler: Layering Principles](https://martinfowler.com/bliki/LayeringPrinciples.html).

### 3.2 Layer và tier khác nhau (Microsoft)

Azure Architecture Center, mục N-tier:

- Chia app thành **layer logic** (presentation, business logic, data access) và **tier vật lý** (triển khai riêng).
- **Closed layer**: mỗi lớp chỉ gọi lớp ngay bên dưới; hạn chế phụ thuộc nhưng có thể thêm lưu lượng mạng thừa. **Open layer**: lớp được gọi bất kỳ lớp nào bên dưới.
- Nhược điểm: phân lớp ngang khiến thay đổi dễ ảnh hưởng nhiều phần.

Nguồn: [Microsoft: N-tier architecture style](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/n-tier), [Microsoft: Common web application architectures](https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/common-web-application-architectures).

### 3.3 Các lớp trong Backend API

```mermaid
flowchart TD
    Req["HTTP request"] --> MW["Middleware: auth, validation, error"]
    MW --> Ctl["Controller"]
    Ctl --> Svc["Service (nghiệp vụ)"]
    Svc --> Repo["Repository (truy cập dữ liệu)"]
    Repo --> DB[("Database")]
```

| Lớp | Trách nhiệm | Nguồn chính thống |
|---|---|---|
| **Middleware** | Việc cắt ngang: xác thực, quyền, validate, lỗi | [Express: Using middleware](https://expressjs.com/en/guide/using-middleware/) |
| **Controller** | Cửa vào HTTP, định tuyến, trả response | [Spring: stereotype annotations](https://docs.spring.io/spring-framework/reference/core/beans/classpath-scanning.html) |
| **Service** | Đặt ra tập thao tác của ứng dụng và điều phối phản hồi cho mỗi thao tác | [Fowler: Service Layer](https://martinfowler.com/eaaCatalog/serviceLayer.html) |
| **Repository** | Làm trung gian giữa domain và lớp ánh xạ dữ liệu, như một "tập đối tượng trong bộ nhớ" | [Fowler: Repository](https://martinfowler.com/eaaCatalog/repository.html) |
| **DTO** | Đối tượng mang dữ liệu qua ranh giới tiến trình | [Fowler: DTO](https://martinfowler.com/eaaCatalog/dataTransferObject.html) |

*(Đã kiểm tra các link trong bảng đều mở được. Cột "Trách nhiệm" của Service, Repository, DTO diễn đạt lại theo định nghĩa trong catalog của Fowler.)*

### 3.4 Middleware (Express)

- Middleware có thể chạy code, sửa request/response, kết thúc chu trình, hoặc chuyển tiếp.
- Nếu không kết thúc chu trình thì **phải gọi `next()`**, nếu không request bị treo.
- **Error handler có 4 tham số** `(err, req, res, next)` và nên đăng ký **sau cùng**, vì chỉ nhận lỗi từ những middleware/route đăng ký trước nó.
- 404 **không phải lỗi**, nên cần middleware "bắt hết" ở cuối chuỗi.
- Express 4 phải tự bắt lỗi async và gọi `next(err)`; Express 5 tự chuyển promise bị reject sang `next(err)`.

Nguồn: [Express: Using middleware](https://expressjs.com/en/guide/using-middleware/), [Express: Error handling](https://expressjs.com/en/guide/error-handling/), [Express 5: Writing middleware](https://expressjs.com/en/5x/guide/writing-middleware/).

Ví dụ LMS *(tự đặt)*: `AuthMiddleware` kiểm tra token, nếu thiếu thì trả 401 và không gọi `next()`.

### 3.5 Controller, Service, Repository trong Spring

Tài liệu Spring: `@Repository`, `@Service`, `@Controller` là các chuyên biệt hoá của `@Component`, tương ứng tầng **persistence, service, presentation**.

- Chúng được **tự phát hiện qua classpath scanning** và đăng ký vào container.
- `@Repository` còn bật **chuyển đổi exception** ở tầng persistence.
- Nên dùng đúng chú thích theo lớp (không dùng chung `@Component`) vì các chú thích này có thể mang thêm ngữ nghĩa ở bản sau.
- `@RestController` = `@Controller` + `@ResponseBody`.

Nguồn: [Spring: Classpath Scanning and Managed Components](https://docs.spring.io/spring-framework/reference/core/beans/classpath-scanning.html), [Spring: package org.springframework.stereotype](https://docs.spring.io/spring-framework/docs/current/javadoc-api/org/springframework/stereotype/package-summary.html).

### 3.6 DTO: cẩn thận khi dùng trong cùng một tiến trình

Fowler định nghĩa DTO là đối tượng chuyển dữ liệu **giữa các tiến trình** để giảm số lần gọi. Trong bài "Local DTO", ông cho rằng dùng DTO giữa các lớp **trong cùng một tiến trình** thường không cần và có thể gây hại; nên bắt đầu bằng Service Layer có chữ ký phương thức dùng đối tượng domain.

Hệ quả cho ghi chú này *(tự rút ra)*: DTO hợp lý ở **ranh giới API** (request/response JSON), còn việc bọc thêm DTO giữa mọi cặp lớp nội bộ là tuỳ chọn, không bắt buộc. Một số bài cộng đồng vẽ chuỗi nhiều lần chuyển đổi (JSON → DTO → entity → model) nhưng đó là phong cách, không phải quy tắc.

Nguồn: [Fowler: Local DTO](https://martinfowler.com/bliki/LocalDTO.html).

### 3.7 Quy tắc phụ thuộc

- Phụ thuộc **một chiều** từ trên xuống (Fowler, Microsoft ở mục 3.1–3.2).
- Service **không nên biết mình được gọi qua HTTP** *(quy ước phổ biến; điều này cũng giúp test nghiệp vụ không cần server)*.
- Liên hệ SOLID đã học: mỗi lớp một trách nhiệm (Single Responsibility), service phụ thuộc interface của repository (Dependency Inversion).

---

## 4. Ví dụ áp dụng cho LMS *(tự đề xuất, cần đối chiếu với thiết kế thật của nhóm)*

**Frontend (SPA):**
- Page: `CourseList`, `CourseDetail`, `MyLearning`
- Hook: `useCourses`, `useEnroll`
- Service: `courseApi`, `enrollmentApi`
- Context: `AuthContext`

**Backend API:**
- `AuthMiddleware`
- `CourseController`, `EnrollmentController`
- `CourseService`, `EnrollmentService`
- `CourseRepository`, `EnrollmentRepository`

Tên bảng khớp [lms-schema.sql](../practice/architecture/lms-schema.sql) (`course`, `enrollment`).

```mermaid
flowchart LR
    subgraph FE["Frontend SPA"]
        P["MyLearning page"] --> H["useEnroll hook"]
        H --> A["enrollmentApi"]
    end
    subgraph BE["Backend API"]
        M["AuthMiddleware"] --> C["EnrollmentController"]
        C --> S["EnrollmentService"]
        S --> R["EnrollmentRepository"]
    end
    A -->|"POST /enrollments (JSON/HTTPS)"| M
    R --> D[("Database")]
```

Luồng "ghi danh khoá học" qua các lớp:

```mermaid
sequenceDiagram
    participant Page as MyLearning page
    participant Hook as useEnroll
    participant Api as enrollmentApi
    participant MW as AuthMiddleware
    participant Ctl as EnrollmentController
    participant Svc as EnrollmentService
    participant Repo as EnrollmentRepository
    Page->>Hook: bấm "Ghi danh"
    Hook->>Api: enroll(courseId)
    Api->>MW: POST /enrollments + token
    alt token hợp lệ
        MW->>Ctl: next()
        Ctl->>Svc: enroll(userId, courseId)
        Svc->>Repo: tồn tại (userId, courseId)?
        Repo-->>Svc: chưa
        Svc->>Repo: lưu enrollment
        Svc-->>Ctl: kết quả
        Ctl-->>Api: 201 Created
    else token thiếu hoặc sai
        MW-->>Api: 401 Unauthorized
    end
    Api-->>Hook: kết quả
    Hook-->>Page: cập nhật giao diện
```

Quy tắc "một học viên chỉ ghi danh một lần" nằm ở **Service** (kiểm tra) và được **ràng buộc UNIQUE ở DB** (đã thử ở schema ngày 29/12).

---

## 5. Cách vẽ sơ đồ Component cho đúng

1. Chọn **một container**, ghi tên container và loại sơ đồ vào tiêu đề.
2. Liệt kê component theo **trách nhiệm**; mỗi ô có tên, công nghệ, mô tả ngắn.
3. Vẽ mũi tên **có nhãn** (làm gì, qua giao thức nào).
4. Thêm các phần tử phụ: container khác, người dùng, hệ thống ngoài mà component nối tới.
5. Thêm chú giải.

Lỗi thường gặp: nhét cả frontend và backend vào một sơ đồ; vẽ từng class thay vì nhóm chức năng (đó là level 4); mũi tên không nhãn; quên ghi công nghệ.

---

## 6. Frontend và Backend gặp nhau ở đâu

- Qua **API** (JSON trên HTTPS). Hợp đồng chính là tài liệu OpenAPI đã học ngày 27/12.
- Frontend không truy cập DB; mọi thứ đi qua backend.
- Xác thực: frontend giữ và gửi token, backend kiểm tra ở middleware.
- Hình dạng dữ liệu (DTO) ở ranh giới API là điểm hai nhóm phải thống nhất.

---

## 7. Câu hỏi tự kiểm tra

1. Theo c4model.com, component là gì và sơ đồ Component có phạm vi gì?
2. Nêu 4 quy tắc ký hiệu của C4.
3. *Lifting state up* là gì? Khi nào nên chuyển sang Context?
4. Khi nào **không** cần Effect trong React?
5. Server state khác client state thế nào? Vì sao nên dùng thư viện riêng cho server state?
6. Controller, Service, Repository mỗi lớp làm gì? Quy tắc "ghi danh một lần" nên kiểm tra ở lớp nào?
7. Error handler trong Express khác middleware thường ở điểm nào, và vì sao phải đăng ký sau cùng?
8. Vì sao Fowler cảnh báo về DTO nội bộ? DTO hợp lý nhất ở đâu?
9. Closed layer và open layer khác nhau thế nào?
10. Vẽ sơ đồ Component cho Backend của LMS, ghi đủ công nghệ và nhãn mũi tên.

---

## Nguồn

**Chính thống / tài liệu chính thức**
- C4 model: [Component diagram](https://c4model.com/diagrams/component) · [Component](https://c4model.com/abstractions/component) · [Notation](https://c4model.com/diagrams/notation)
- React: [Sharing State](https://react.dev/learn/sharing-state-between-components) · [Managing State](https://react.dev/learn/managing-state) · [Context](https://react.dev/learn/passing-data-deeply-with-context) · [Reducer + Context](https://react.dev/learn/scaling-up-with-reducer-and-context) · [You Might Not Need an Effect](https://react.dev/learn/you-might-not-need-an-effect) · [Custom Hooks](https://react.dev/learn/reusing-logic-with-custom-hooks)
- [TanStack Query](https://tanstack.com/query/latest)
- Express: [Using middleware](https://expressjs.com/en/guide/using-middleware/) · [Error handling](https://expressjs.com/en/guide/error-handling/)
- Spring: [Classpath Scanning and Managed Components](https://docs.spring.io/spring-framework/reference/core/beans/classpath-scanning.html)
- Microsoft: [N-tier architecture style](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/n-tier)

**Tác giả uy tín (Martin Fowler)**
- [Presentation Domain Data Layering](https://martinfowler.com/bliki/PresentationDomainDataLayering.html) · [Layering Principles](https://martinfowler.com/bliki/LayeringPrinciples.html) · [Repository](https://martinfowler.com/eaaCatalog/repository.html) · [Local DTO](https://martinfowler.com/bliki/LocalDTO.html) · [Catalog of PoEAA](https://martinfowler.com/eaaCatalog/)

**Tham khảo cộng đồng / thương mại (độ tin cậy thấp hơn)**
- [Visual Paradigm: C4 Container vs Component](https://s.visual-paradigm.com/guide/comprehensive-guide-c4-container-vs-component-diagrams/) · [freeCodeCamp: structure React projects](https://www.freecodecamp.org/news/a-better-way-to-structure-react-projects/)
