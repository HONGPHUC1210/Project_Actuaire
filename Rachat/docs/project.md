# \projetrachat : hướng dẫn dự án

Tài liệu này giải thích dự án làm gì và vì sao, theo thứ tự Step 0 đến Step 9 của notebook `projetrachat_altineo.ipynb`. Đọc tài liệu này trước, rồi mở notebook: mỗi section trong notebook trùng số với mục ở đây.

Quy ước nhãn cho mọi con số trong dự án:
- SOURCÉ: lấy từ tài liệu có nguồn.
- ILLUSTRATIF: mình tự đặt để chạy mô hình, không phải số thật.
- DÉRIVÉ: suy ra từ số khác.
- À VÉRIFIER: chưa kiểm tra xong.
- À TRANCHER: điểm còn mở, đang dùng giá trị mặc định.
- LOGIQUE: bắt buộc về logic nhưng chưa đọc được nguyên văn trong nguồn.
- ISSU DE LA LITTÉRATURE: lấy từ công trình nghiên cứu, không phải văn bản quy định.

## 1. Dự án trả lời câu hỏi gì

Một người nạp 100 000 € vào hợp đồng épargne en euros **GMF Altinéo**. GMF cam kết giữ vốn cho khách, ghi lãi mỗi năm, và khách có thể rút bất cứ lúc nào. Câu hỏi:

> Trong 30 năm, GMF lãi bao nhiêu trên hợp đồng này (PVFP, valeur actuelle des profits futurs), và con số đó nhạy cảm thế nào với lãi suất thị trường, hành vi rút tiền (rachat), sàn lãi suất bảo đảm (TMG) và chi phí?

Đây là **profit testing**: dựng một mô hình chiếu dòng tiền 30 năm rồi xem lợi nhuận đổi thế nào khi các giả định đổi.

Điều dự án **không** làm: nó không tính lợi nhuận thật của GMF. Nó cho thấy **cơ chế** trên một trường hợp minh họa. Phần lớn số liệu là ILLUSTRATIF.

## 2. Hai cơ chế tạo ra bài toán

1. **Actif đi chậm hơn thị trường.** GMF đầu tư vào trái phiếu trả coupon cố định. Khi lãi suất thị trường tăng, danh mục chỉ đổi dần (mỗi năm chỉ phần đáo hạn được tái đầu tư theo lãi suất mới). Nên lãi GMF ghi cho khách thấp hơn lãi suất ngoài thị trường.
2. **Khách phản ứng.** Khách thấy mình nhận ít hơn thị trường thì rút tiền đi chỗ khác (rachat conjoncturel). GMF mất dần số tiền đang quản lý, và vì GMF kiếm tiền trên số tiền đó nên lợi nhuận giảm.

Hai cơ chế này gộp thành **effet de ciseau** (hiệu ứng cái kéo): lãi suất thị trường tăng thì lãi ghi cho khách tụt lại, khách rút, GMF mất lợi nhuận.

## 3. Dây chuyền tính toán (bức tranh toàn cảnh)

```
m_t (lãi suất thị trường)
   │  Step 3: actif đuổi theo thị trường với độ trễ D
   ▼
y_t (lợi suất actif của GMF)
   │  Step 3: GMF ghi cho khách y_t trừ phí c, có sàn g
   ▼
r_t (taux servi: lãi ghi cho khách)
   │  Step 4: so với lãi suất khách kỳ vọng TA_t
   ▼
Delta_t = r_t trừ TA_t
   │  Step 4: luật rachat ACPR
   ▼
lambda_t (tỷ lệ khách rút trong năm)
   │  Step 2: cập nhật PM với r, lambda, q (tỷ lệ tử vong)
   ▼
PM_t (provision mathématique: tổng épargne khách còn trong hợp đồng)
   │  Step 5: marge = PM nhân (y trừ r trừ e)
   ▼
Marge_t  →  PVFP, point mort (Step 5)  →  Best Estimate (Step 6)
   │
   ▼
Step 7: đổi giả định xem PVFP đổi thế nào
Step 8: kiểm tra mô hình không tự mâu thuẫn
Step 9: kết quả cuối và phân tích
```

Thứ tự **dạy** là Step 0, 1, 2, 3, 4, 5. Thứ tự **tính** trong mô hình là m, y, r, Delta, lambda, PM, marge. Step 2 (cập nhật PM) được học trước dù nó dùng r và lambda tính ở Step 3 và 4, vì cơ chế của PM dễ hiểu nhất khi coi r, lambda, q là số cho trước.

## 4. Từng Step

### Step 0: Bối cảnh và sản phẩm tham chiếu

**Làm gì:** nêu bài toán và gắn nó vào một sản phẩm thật để mọi con số có chỗ bám.

**Sản phẩm GMF Altinéo** (theo encadré d'information):
- Hợp đồng nhóm vì sinh mạng bằng euro, không có unités de compte (monosupport), nạp tiền tự do.
- Bảo đảm vốn: tối thiểu bằng số tiền nạp ròng phí. Encadré không nêu lãi suất tối thiểu hằng năm, nên $g = 0$.
- Participation aux bénéfices (PB): 100 % solde du compte de résultats sau khi đã chia ít nhất 90 % solde du compte financier.
- Rút tiền (rachat) trả trong 10 ngày làm việc, không phí rút.
- Phí nạp tối đa 3 %, phí quản lý 0,5 %/năm.
- Thông cáo GMF/Covéa ngày 07/01/2025: taux 2024 là 2,70 %, net de frais de gestion, trước thuế và prélèvements sociaux.

**Dòng tiền ví dụ:** nạp 100 000 €, trừ phí nạp 3 % còn $PM_0 = 97\,000$ €. GMF đầu tư 97 000 € vào actif général, cuối năm ghi lãi cho khách, giữ phần chênh làm phí và lợi nhuận.

**Giới hạn của V1:** chưa mô hình hóa PB và PPB (provision pour participation aux bénéfices, quỹ làm mượt lãi), chỉ một lần nạp tiền, chỉ rút toàn phần, không có lỗ khi bán trái phiếu.

### Step 1: Input

**Làm gì:** liệt kê mọi thứ mô hình cần biết trước khi chạy, mỗi số có nhãn nguồn.

Các số chính của cas central:
- $P_0 = 100\,000$ € (ILLUSTRATIF), frais d'entrée 3 % (SOURCÉ), $c = 0{,}5\,\%$/năm (SOURCÉ), $g = 0$ (SOURCÉ).
- $m_t$ phẳng 3,2 %, $D = 8$ (ILLUSTRATIF, độ trễ tái đầu tư).
- $y_0 = 3{,}2\,\%$ (DÉRIVÉ): GMF công bố $r = 2{,}70\,\%$, với $g = 0$ sàn không hoạt động nên $r = y - c$, suy ra $y = 2{,}70 + 0{,}50 = 3{,}20\,\%$. Đây là ước lượng nhất quán với số đã công bố, không phải số công bố.
- $e = 0{,}3\,\%$: chi phí thực GMF bỏ ra (quản trị, hệ thống, xử lý hồ sơ). Khác với $c$ là phí GMF **thu** của khách. Số thật là dữ liệu nội bộ, nên ILLUSTRATIF.
- $\lambda^{struct} = 3\,\%$ (ILLUSTRATIF), luật rachat ACPR (xem Step 4).
- $q_{x+t}$: tử vong theo tuổi. Mặc định là luật Gompertz-Makeham minh họa, bảng TH/TF 00-02 dùng làm độ nhạy.
- Horizon $T = 30$ năm.

**Model point:** một hợp đồng đại diện cho cả nhóm hợp đồng giống nhau, mang theo tổng số tiền của nhóm. V1 dùng một model point cho dễ hiểu.

### Step 2: Động học của PM

**Làm gì:** trả lời "mỗi năm, tổng épargne của khách thay đổi thế nào?"

$PM_t$ là số tiền GMF đang nợ khách ở đầu năm $t$. Mỗi năm:

1. Ghi lãi: $PM_t^{+} = PM_t\,(1 + r_t)$.
2. Một phần khách mất: $Deces_t = q_{x+t}\,PM_t^{+}$.
3. Một phần khách còn sống rút tiền: $Rachat_t = (1 - q_{x+t})\,\lambda_t\,PM_t^{+}$.
4. Còn lại ở trong hợp đồng: $PM_{t+1} = PM_t^{+}\,(1 - q_{x+t})\,(1 - \lambda_t)$.

**Ví dụ với 97 000 €, r = 2,7 %, q = 0,2 %, lambda = 3 %:** $PM_0^{+} = 99\,619$, décès 199,2, rachat 2 982,6, $PM_1 = 96\,437{,}2$.

**Kiểm tra cân đối:** $PM_t^{+} = PM_{t+1} + Deces_t + Rachat_t$ phải đúng mọi năm.

**Hiểu được gì:** lãi làm PM tăng khoảng 2,7 %, tử vong và rút làm giảm khoảng 3,2 %, nên PM co dần (run-off). Ở épargne, tử vong chỉ là một đường ra, GMF trả đúng số épargne hiện có, không tạo lãi hay lỗ. Nên $\lambda$ quan trọng hơn $q$ với lợi nhuận.

### Step 3: Actif và taux servi

**Làm gì:** tạo ra $y_t$ (GMF kiếm được bao nhiêu) và $r_t$ (GMF ghi cho khách bao nhiêu).

$$y_t = \left(1 - \tfrac{1}{D}\right) y_{t-1} + \tfrac{1}{D}\, m_t, \qquad r_t = \max(g,\ y_t - c)$$

- Với $D = 8$, mỗi năm 1/8 danh mục được tái đầu tư theo lãi suất mới, 7/8 giữ lợi suất cũ.
- $r_t = y_t - c$: khách nhận lợi suất trừ phí quản lý. $\max(g, \cdot)$ là sàn bảo đảm: nếu $y_t - c < g$ thì GMF vẫn phải ghi $g$ và tự chịu phần thiếu.
- Taux servi **không** được hứa trước: GMF công bố sau khi hết năm. Công thức trên là xấp xỉ giả định GMF trả hết lợi suất trừ phí, không làm mượt.

**Ví dụ +200 pb:** $m$ nhảy từ 3,2 % lên 5,2 %. Năm 1: $y_1 = \tfrac78 \cdot 3{,}2 + \tfrac18 \cdot 5{,}2 = 3{,}45\,\%$, $r_1 = 2{,}95\,\%$, khoảng cách với thị trường $\Delta_1 = 2{,}95 - 5{,}2 = -2{,}25\,\%$. Khoảng cách này chỉ khép dần (còn khoảng −0,64 % sau 20 năm).

**Ba điều cần nhớ:**
1. Ở thị trường phẳng, $\Delta = -c = -0{,}5\,\%$, không về 0. Điều này quyết định luật basse hay haute có kích hoạt rachat conjoncturel hay không.
2. Lãi suất tăng: khoảng cách mở ngay năm 1, khép chậm. Đó là effet de ciseau.
3. Lãi suất giảm: sàn $g$ chỉ hoạt động rất muộn (khoảng 16 năm ở kịch bản −250 pb với $g = 0{,}5\,\%$), còn với $g = 0$ gần như không bao giờ.

### Step 4: Luật rachat, từ Delta ra lambda

**Làm gì:** trả lời "khoảng cách $\Delta_t$ khiến bao nhiêu % khách rút?"

$$\lambda_t = \min\big(1,\ \max(0,\ \lambda^{struct} + \lambda^{conj}(\Delta_t))\big), \qquad \Delta_t = r_t - TA_t$$

**Hai phần của lambda** (ký hiệu của ACPR):
- **RS (Rachat Structurel)**, tức $\lambda^{struct}$: khách rút vì lý do cuộc sống (cần tiền, mua nhà, thừa kế), không liên quan lãi suất. Mình đặt 3 %/năm (ILLUSTRATIF).
- **RC (Rachat Conjoncturel)**, tức $\lambda^{conj}$: khách rút thêm (hoặc bớt) vì lãi suất. RC dương khi khách thấy mình thiệt. $RC_{\max}$ và $RC_{\min}$ là giá trị lớn nhất và nhỏ nhất RC có thể nhận.

**$TA_t$ (taux attendu):** lãi suất khách kỳ vọng. Khách thấy lãi suất thị trường nên coi đó là chuẩn. Tài liệu ACPR gợi ý dùng TME (lãi suất trái phiếu 10 năm). V1: $TA_t = m_t$.

**Hàm RC có 5 đoạn** (đường gấp khúc, tham số trong luật basse và haute):
1. $\Delta < \alpha$: RC bão hòa ở $RC_{\max}$ (rút tối đa).
2. $\alpha \le \Delta < \beta$: RC tăng tuyến tính từ 0 đến $RC_{\max}$ khi $\Delta$ càng âm.
3. $\beta \le \Delta \le \gamma$: **vùng chết**, RC = 0. Khách chưa phản ứng vì chênh nhỏ không đáng công chuyển chỗ.
4. $\gamma < \Delta < \delta$: RC âm dần (khách được trả hơn kỳ vọng nên rút ít hơn bình thường).
5. $\Delta \ge \delta$: RC bão hòa ở $RC_{\min}$.

**Hai luật bao (tunnel) của ACPR** (xem phần trạng thái bên dưới):
- Basse: $\alpha = -6\,\%$, $\beta = -2\,\%$, $\gamma = +1\,\%$, $\delta = +2\,\%$, $RC_{\min} = -6\,\%$, $RC_{\max} = +20\,\%$.
- Haute: $\alpha = -4\,\%$, $\beta = 0$, $\gamma = +1\,\%$, $\delta = +4\,\%$, $RC_{\min} = -4\,\%$, $RC_{\max} = +40\,\%$.

**Ví dụ chạy từ đầu (+200 pb, năm 1):** $\Delta_1 = -2{,}25\,\%$.
- Luật basse: $RC = 20\,\% \cdot \frac{-2{,}25 + 2}{-6 + 2} = 1{,}25\,\%$, nên $\lambda = 3\,\% + 1{,}25\,\% = 4{,}25\,\%$.
- Luật haute: $RC = 40\,\% \cdot \frac{-2{,}25}{-4} = 22{,}5\,\%$, nên $\lambda = 25{,}5\,\%$.

Cùng một kịch bản, một luật cho khoảng 4 % khách rút, luật kia khoảng 25 %. Đó là lý do chọn vị trí trong tunnel là quyết định lớn nhất trong các giả định về hành vi (về PVFP thì $e$ và $c$ còn tác động mạnh hơn, xem Step 7).

**Trạng thái nguồn của luật này (trung thực về cái gì chắc, cái gì chưa):**
- Cấu trúc cộng $\lambda = RS + RC$: ACPR (ONC 2013, mục 2.4) nói rõ. SOURCÉ.
- RC phụ thuộc chênh lệch giữa taux servi và taux attendu: SOURCÉ.
- Vùng chết giữa hai ngưỡng và bão hòa hai đầu: SOURCÉ (mô tả bằng lời).
- Chặn $\lambda$ trong [0, 1]: hợp lý về logic, nhưng công thức tổng trong PDF bị lỗi khi trích, nguyên văn chưa xác nhận.
- Dạng đường thẳng từng đoạn: lấy từ mémoire Rozes (2021), ONC không đọc được.
- Sáu số của hai luật và thứ tự cột: đọc từ bảng trích, thứ tự cột là suy luận. **À VÉRIFIER** bằng mắt trên trang 6 của PDF gốc.

**Hypothèse chưa kiểm định:** việc khách thật sự cộng được RS + RC là giả thuyết. ACPR dùng cấu trúc này làm tham chiếu cho bài tập chuẩn bị Solvabilité II, họ không công bố nó đã được kiểm định. Mình theo nó vì không có dữ liệu GMF, không phải vì nó đã được chứng minh.

### Step 5: Marge, PVFP, point mort

**Làm gì:** đo GMF lãi bao nhiêu mỗi năm và tổng cộng.

$$Marge_t = PM_t\,(y_t - r_t - e)$$

Phân tích marge thành hai phần:

$$Marge_t = \underbrace{PM_t\,(c - e)}_{\text{marge sur frais}} \; - \; \underbrace{PM_t\,\max\big(0,\ g - (y_t - c)\big)}_{\text{chi phí của sàn bảo đảm}}$$

Marge sur frais là phần GMF giữ lại sau khi trừ chi phí thật. Chi phí sàn bảo đảm chỉ xuất hiện khi lãi thị trường thấp hơn sàn.

**Ví dụ năm 0:** $97\,000 \times (3{,}2 - 2{,}7 - 0{,}3)\,\% = 97\,000 \times 0{,}2\,\% = 194$ €.

**PVFP** là tổng marge các năm, mỗi năm chiết khấu về hiện tại:

$$PVFP = \sum_t v_{t+1}\,Marge_t, \qquad \text{marge de profit} = PVFP / P_0$$

Với cas central, luật basse: PVFP khoảng 3 259 €, tức 3,26 % của $P_0$. Con số 3 457 € là giá trị recette, tính với $q$ cố định 0,2 %.

**Point mort** (điểm hòa vốn): GMF bỏ ra chi phí thu nhận hợp đồng $K_0$ (hoa hồng, chi phí mở hồ sơ). Mình đặt $K_0 = 4\,\%$ của $P_0$ (ILLUSTRATIF, À TRANCHER), trong khi phí nạp thu 3 %, nên khoản bỏ ra ròng ban đầu là 1 000 €. Point mort là năm đầu tiên tổng marge đã chiết khấu vượt 1 000 €. Với số minh họa: khoảng cuối năm thứ 6 (luật basse) và cuối năm thứ 7 (luật haute). Nếu không có $K_0$, hợp đồng sinh lãi ngay năm 0, point mort tầm thường.

**Đọc kết quả cas central:**

| | Luật basse | Luật haute |
|---|---|---|
| PVFP (chỉ tính marge) | 3 259 € | 1 966 € |
| PVFP trừ khoản bỏ ra ròng 1 000 € | 2 259 € | 966 € |
| PVFP cộng frais d'entrée, nếu không có $K_0$ | 6 259 € | 4 966 € |
| Point mort | cuối năm 6 | cuối năm 7 |

**Cẩn thận với point mort:** định nghĩa "năm đầu tiên vượt 1 000 €" chỉ đúng nếu sau đó marge vẫn dương. Ở kịch bản −250 pb với $g = 1\,\%$, marge lũy kế vượt 1 000 € ở năm 6, rồi sàn bảo đảm bắt đầu tốn tiền (từ $t = 9$) và PVFP cuối cùng là **−468 €**.

### Step 6: Best Estimate

**Làm gì:** tính giá trị hiện tại của mọi khoản GMF phải trả cho khách (tử vong, rút tiền, và số dư cuối kỳ).

$$BE = \sum_t v_{t+1}\,(Deces_t + Rachat_t) + v_T\,PM_T$$

- Ở cas central: BE khoảng 88 852 € (luật basse) so với $PM_0 = 97\,000$ €.
- **Kiểm tra thú vị:** khi chiết khấu bằng đúng $y$ (cas phẳng), $PM_0 - BE$ bằng giá trị hiện tại của phí $c \cdot PM_t$. Vì marge sur frais là $(c - e)/c$ của phần đó, nên $PVFP = \frac{c - e}{c} \times (PM_0 - BE) = 0{,}4 \times 8\,148 \approx 3\,259$. Hai cách tính độc lập ra cùng một số, nên là phép thử mô hình.
- BE ở đây chỉ là chỉ số nhất quán trên một trường hợp minh họa. Không có marge de risque, không có TVOG (valeur temps des options), không phải số quy định.

### Step 7: Kịch bản và độ nhạy

**Làm gì:** đổi từng giả định và xem PVFP đổi bao nhiêu.

- **Lãi suất:** trung tâm, ±100 pb, +200 pb, −250 pb, và tăng dần 200 pb trong 3 năm.
- **Luật rachat:** basse hay haute.
- **Sàn $g$:** 0 %, 0,5 %, 1 %.
- **$\lambda^{struct}$:** cộng trừ 25 %.
- **Chi phí và tham số khác:** $c$, $e$, $D$ (5, 8, 12), horizon $T$ (30, 50, 70).

Kết quả cần có: bảng PVFP theo kịch bản, biểu đồ tornado (xếp hạng độ nhạy), biểu đồ quỹ đạo $\lambda_t$ và $PM_t$.

Thứ bạn nên thấy: PVFP nhạy nhất với **$e$ và $c$** (đổi 0,1 điểm làm PVFP đổi khoảng 1 600 €, vì marge $c - e$ chỉ có 0,2 %), sau đó mới đến **vị trí trong tunnel ACPR** (3 259 € xuống 1 966 € khi đổi từ basse sang haute). $g$ không ảnh hưởng ở cas central.

**PVFP theo kịch bản lãi suất** (chiết khấu phẳng 3,2 %):

| Kịch bản | Luật basse | Luật haute |
|---|---|---|
| Trung tâm | 3 259 € | 1 966 € |
| +100 pb | 3 463 € | 1 440 € |
| −100 pb | 3 077 € | 2 545 € |
| +200 pb | 3 643 € | 1 086 € |
| −250 pb | 3 000 € | 2 622 € |
| +200 pb tăng dần | 3 641 € | 1 175 € |

Đọc bảng: với luật haute, lãi tăng thì khách rút nhiều và PVFP giảm, lãi giảm thì ngược lại. Với luật basse, khách gần như không phản ứng nên chiều lại khác.

**Cách chiết khấu làm đổi kết luận.** Nếu chiết khấu theo lãi của kịch bản thay vì 3,2 % cố định, luật basse cho: +200 pb 2 922 € (thấp hơn trung tâm), −250 pb 3 921 € (cao hơn trung tâm). Khi trình bày luôn phải nói rõ đang chiết khấu kiểu nào.

**Độ nhạy quanh cas central** (luật basse, PVFP gốc 3 259 €):

| Giả định đổi | PVFP | Chênh |
|---|---|---|
| $e$ = 0,2 % / 0,4 % | 4 889 € / 1 630 € | +1 630 / −1 630 |
| $c$ = 0,6 % / 0,4 % | 4 836 € / 1 647 € | +1 577 / −1 612 |
| Luật haute | 1 966 € | −1 294 |
| Horizon 50 / 70 năm | 3 632 € / 3 638 € | +373 / +378 |
| $\lambda^{struct}$ = 2,25 % / 3,75 % | 3 559 € / 2 994 € | +300 / −265 |
| Bảng TF / TH 00-02 | 3 332 € / 3 086 € | +73 / −173 |
| $D$ = 5 / 12 | 3 259 € | 0 |
| $g$ = 0,5 % / 1 % | 3 259 € | 0 |

$D$ và $g$ bằng 0 ở trung tâm không có nghĩa là chúng vô dụng: thị trường phẳng thì $y_t$ không đổi. Chúng chỉ tác động sau một cú sốc.

**Vai trò của $D$ sau cú sốc** (PVFP):

| $D$ | +200 pb basse | +200 pb haute | −250 pb basse | −250 pb haute |
|---|---|---|---|---|
| 5 năm | 3 780 € | 1 305 € | 2 842 € | 2 353 € |
| 8 năm | 3 643 € | 1 086 € | 3 000 € | 2 622 € |
| 12 năm | 3 507 € | 966 € | 3 186 € | 2 820 € |

$D$ càng lớn, danh mục đổi càng chậm: bất lợi khi lãi tăng, có lợi khi lãi giảm.

**Vai trò của $g$ khi lãi giảm 250 pb** (luật basse): $g = 0$ cho 3 000 €, $g = 0{,}5\,\%$ cho 2 497 € (tốn từ $t = 16$), $g = 1\,\%$ cho −468 € (tốn từ $t = 9$).

### Step 8: Kiểm tra mô hình

**Làm gì:** chứng minh mô hình không tự mâu thuẫn trước khi tin vào kết quả.

Các kiểm tra chính: cân đối PM mỗi năm, $PM_0$ đúng bằng phí nạp ròng, các trường hợp biên (lãi ghi bằng lợi suất và $e = 0$ thì marge bằng 0), luật rachat liên tục và đơn điệu, một cách tính độc lập cho cùng kết quả (hai lần cài đặt khớp nhau), đối chiếu giá trị recette, và kiểm tra horizon.

**Kiểm tra horizon sẽ báo FAIL, và đó là điều cần hiểu chứ không cần giấu.** Quy tắc tham chiếu là sau 30 năm PM còn dưới 10 % của $PM_0$. Với $\lambda^{struct} = 3\,\%$ cố định, ở cas central PM còn khoảng 58,8 % (luật basse) hoặc 12,0 % (luật haute); với $q$ cố định 0,2 % là 84 % và 17 %. Nghĩa là cắt ở 30 năm bỏ sót phần marge tương lai trên số tiền còn lại, nên PVFP bị **đánh giá thấp** do cắt cụt. Cách xử lý đúng là nói rõ và vẽ PVFP theo horizon 10, 20, 30, 50, 70 năm để thấy mức hội tụ.

**Kết quả:** 34 contrôles, **30 PASS và 4 FAIL**. Cả 4 FAIL đều là kiểm tra horizon (2 luật, 2 giả định tử vong). Ngoài ra có 36 kiểm tra nhỏ ở Step 1 đến 6, đều PASS.

11 nhóm kiểm tra: (1) $PM_0$; (2) cân đối PM; (3) trường hợp biên; (4) TMG không hoạt động thì marge bằng $PM\,(c - e)$; (5) công thức đóng của $y_t$; (6) luật rachat; (7) tử vong tăng theo tuổi; (8) cài đặt độc lập bằng vòng lặp Python; (9) đồng nhất thức PVFP và BE; (10) giá trị recette; (11) horizon.

**PVFP theo horizon** (cas central):

| $T$ | 10 | 20 | 30 | 50 | 70 |
|---|---|---|---|---|---|
| Luật basse | 1 588 € | 2 633 € | 3 259 € | 3 632 € | 3 638 € |
| PM còn lại | 92,2 % | 79,8 % | 58,8 % | 4,6 % | 0,0 % |
| Luật haute | 1 287 € | 1 788 € | 1 966 € | 2 024 € | 2 024 € |
| PM còn lại | 54,3 % | 27,7 % | 12,0 % | 0,3 % | 0,0 % |

Từ khoảng 50 năm PVFP gần như không tăng nữa. Cắt ở 30 năm thiếu khoảng 10 % (basse) và 3 % (haute) so với 70 năm.

### Step 9: Kết quả cuối và phân tích

**Làm gì:** gom kết quả và viết lời giải thích từ chính con số tính ra.

Nội dung: bảng tóm tắt cas central, bảng so sánh kịch bản, 3 đến 4 biểu đồ chính, và phân tích gồm bảy ý: nguồn gốc của marge, effet de ciseau, vị trí trong tunnel, vai trò của sàn $g$, horizon, các giới hạn, và điều có thể và không thể kết luận.

**Kết luận được:** cơ chế. Lãi suất tăng thì khách rút nhiều hơn, nhưng PVFP tăng hay giảm còn tùy luật rachat và cách chiết khấu: với +200 pb và chiết khấu phẳng, luật basse cho PVFP tăng 383 €, luật haute giảm 880 €; chiết khấu theo lãi của kịch bản thì luật basse cũng giảm (337 €). Sàn $g = 0$ không tốn gì trong các kịch bản đã thử. Trong các giả định về hành vi, vị trí tunnel là nhạy nhất.

**Kết luận không được:** lợi nhuận thật của GMF trên Altinéo, vì $e$, $\lambda^{struct}$, mortality và $y_0$ đều là giả định hoặc suy ra.

**Bảng tóm tắt cas central:**

| | Luật basse | Luật haute |
|---|---|---|
| $PM_0$ | 97 000 € | 97 000 € |
| PVFP (30 năm) | 3 259 € | 1 966 € |
| Marge de profit | 3,26 % | 1,97 % |
| Point mort | cuối năm 6 | cuối năm 7 |
| Best Estimate | 88 852 € | 92 086 € |
| $PM_{30} / PM_0$ | 58,8 % | 12,0 % |

**Câu trả lời ngắn cho câu hỏi của dự án** (để trình bày miệng): trên trường hợp minh họa, hợp đồng 100 000 € tạo ra PVFP khoảng 2 000 đến 3 300 € tùy hành vi rút tiền. Lợi nhuận mỏng vì marge $c - e$ chỉ 0,2 %, nên nhạy nhất với phí; kế đến là luật rachat. Chiều tác động của lãi suất phụ thuộc vào giả định hành vi và cách chiết khấu.

## 5. Bảng thuật ngữ

- **Fonds en euros / épargne en euros:** quỹ bảo đảm vốn, lãi ghi hằng năm.
- **PM (provision mathématique):** số tiền nhà bảo hiểm nợ khách.
- **Taux servi ($r_t$):** lãi ghi cho khách trong năm, công bố sau cuối năm.
- **TMG (taux minimum garanti, $g$):** sàn lãi suất cam kết trước. Altinéo: bảo đảm vốn, $g = 0$.
- **PB / PPB:** participation aux bénéfices / provision pour participation aux bénéfices (quỹ làm mượt lãi chia cho khách). V1 chưa mô hình hóa.
- **Rachat:** khách rút tiền. Total ở V1. **RS** structurel và **RC** conjoncturel.
- **Delta ($\Delta_t$):** $r_t - TA_t$, khoảng cách giữa lãi nhận và lãi kỳ vọng.
- **TA (taux attendu), TME:** lãi suất khách kỳ vọng, proxy lãi suất trái phiếu 10 năm.
- **Effet de ciseau:** lãi suất thị trường tăng làm taux servi tụt lại và khách rút.
- **$D$:** độ trễ tái đầu tư của danh mục, mô phỏng thời gian trung bình tái đầu tư.
- **$c$ và $e$:** $c$ là phí GMF thu của khách, $e$ là chi phí thật GMF bỏ ra. $c - e$ là marge sur frais.
- **PVFP:** valeur actuelle des profits futurs.
- **Point mort:** năm lợi nhuận tích lũy bù được chi phí thu nhận.
- **Best Estimate (BE):** giá trị hiện tại kỳ vọng của các khoản phải trả khách.
- **ACPR, ONC:** cơ quan giám sát bảo hiểm Pháp, và Orientation Nationale Complémentaire (tài liệu chuẩn bị Solvabilité II, 2013).
- **Model point:** hợp đồng đại diện cho cả nhóm.
- **Run-off:** danh mục co dần, không nhận hợp đồng mới.

## 6. Cách đọc notebook

Mỗi section trong notebook có cùng khung:
1. **But:** vì sao có bước này.
2. **Méthode:** công thức và cách tính.
3. **Hypothèses:** giả định, kèm nhãn nguồn.
4. **Input:** biến vào, từ đâu ra.
5. **Output:** bảng hay biến đưa sang bước sau.
6. Code, rồi **Lecture des résultats** (chữ giải thích viết từ chính con số vừa tính).

Gợi ý: đọc mục tương ứng trong tài liệu này, đọc phần But và Méthode trong notebook, bỏ qua code ở lần đọc đầu, rồi đọc Lecture des résultats. Chỉ mở code khi muốn biết một con số được tính ra thế nào.

**Các file trong dự án:**

| File | Nội dung |
|---|---|
| `notebooks/projetrachat_altineo.ipynb` | Toàn bộ mô hình, tự chạy, không import code ngoài |
| `outputs/projetrachat_altineo.html` | Notebook đã chạy, mở bằng trình duyệt |
| `outputs/scenarios.csv` | Bảng số của các kịch bản và độ nhạy |
| `outputs/projection_5_ans.csv` | 5 năm đầu, để kiểm tra lại bằng Excel |
| `data/raw/` | Bảng tử vong và đường cong EIOPA (EIOPA chưa dùng) |
| `docs/PRD_Etude_Rentabilite_Epargne_Euros.md`, `docs/sources.md` | Tài liệu tiếng Pháp và nguồn |

**Cách chạy lại** (PowerShell, trong thư mục `Rachat`):

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m jupyter nbconvert --to notebook --execute --inplace notebooks/projetrachat_altineo.ipynb
python -m jupyter nbconvert --to html --output-dir outputs notebooks/projetrachat_altineo.ipynb
```

Phải kích hoạt `venv` trước, nếu không notebook có thể chạy bằng Python chung của máy. Trong VS Code thì chọn kernel là Python của `venv`.

## 7. Điều còn mở

Đây là các quyết định chưa chốt, mô hình đang dùng giá trị mặc định:
- $K_0$ (hiện 4 % của $P_0$) và cách tính frais d'entrée trong point mort.
- Vị trí trong tunnel ACPR (mặc định basse, haute dùng cho độ nhạy).
- $\lambda^{struct}$ cố định 3 % hay giảm theo ancienneté.
- Nguồn bảng tử vong TH/TF (hiện dùng luật minh họa).
- Kiểm tra bằng mắt sáu tham số luật ACPR ở trang 6 ONC 2013.
- Đọc notice đầy đủ của Altinéo: "Taux de rendement net au 31 décembre", "Disponibilité de l'épargne", "Valeur de rachat au terme de chacune des 8 premières années".
- Chọn horizon: 30 năm (hiện tại, bị cắt cụt) hay 50 năm.

## 8. Tự kiểm tra mức hiểu

Sau khi đọc xong, bạn nên trả lời được mà không cần nhìn:
1. Vì sao $r_t$ thấp hơn $y_t$ đúng $c$, và hệ quả cho $\Delta$ ở thị trường phẳng?
2. Vì sao $\lambda$ ảnh hưởng PVFP nhiều hơn $q$?
3. Vì sao cùng kịch bản +200 pb luật basse và haute cho PVFP rất khác nhau?
4. Vì sao sàn $g = 0$ không tốn gì kể cả khi lãi suất giảm?
5. Vì sao cắt horizon ở 30 năm làm PVFP bị đánh giá thấp?
6. Điều gì trong luật rachat là SOURCÉ, điều gì chỉ là hợp lý, điều gì cần kiểm tra?
7. Vì sao kết quả của dự án nói về cơ chế chứ không phải lợi nhuận thật của GMF?

Bài tập tính tay: luật haute, $\Delta = -3\,\%$, $\lambda^{struct} = 3\,\%$ thì $\lambda$ bằng bao nhiêu? (Gợi ý: nằm ở đoạn 2, và kết quả sẽ khớp với mô hình ở Step 4.)

### Đáp án (tự trả lời trước khi đọc)

1. Mô hình đặt $r_t = \max(g,\ y_t - c)$; sàn không hoạt động nên $r = y - c$. Thị trường phẳng thì $y = m$, nên $\Delta = -c = -0{,}5\,\%$.
2. Rachat mỗi năm 3 % đến hơn 25 %, tử vong ở tuổi 50 chỉ khoảng 0,3 %. Đổi $\lambda^{struct}$ 25 % làm PVFP đổi khoảng 300 €, đổi bảng tử vong chỉ 73 đến 173 €.
3. Ở $\Delta_1 = -2{,}25\,\%$, luật basse vừa ra khỏi vùng chết (bắt đầu từ −2 %), luật haute đã ở sâu trong đoạn tăng (bắt đầu từ 0) và có mức tối đa gấp đôi.
4. Vì $y_t - c$ vẫn dương trong mọi kịch bản đã thử (lợi suất actif giảm chậm), nên sàn 0 % không bao giờ chạm.
5. Vì còn nhiều PM chưa rút ở năm 30, và marge sinh ra trên số đó sau năm 30 bị bỏ qua.
6. SOURCÉ (theo lần đọc lại ONC): cấu trúc RS + RC, phụ thuộc vào chênh taux servi và taux attendu, vùng chết và bão hòa. LOGIQUE: chặn trong [0, 1]. Lấy từ Rozes: dạng đường gấp khúc. À VÉRIFIER: sáu số của mỗi luật.
7. Vì $e$, $\lambda^{struct}$, tử vong, $K_0$ là giả định, $y_0$ là số suy ra, và PB, PPB, moins-values chưa được mô hình hóa.

Bài tập: $RC = 40\,\% \times \frac{-3 - 0}{-4 - 0} = 30\,\%$, nên $\lambda = 3\,\% + 30\,\% = 33\,\%$.
