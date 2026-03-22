// This is already partially implemented in app/page.tsx, but I'll add more mock data and robust handling
// for different queries to show off the features.
import { Citation } from '@/types/chat';

export const mockLegalDocs: Record<string, string> = {
  "luat-thuong-mai-2005": `# Luật Thương mại 2005
## Mục 2. Phạt vi phạm

**Điều 300. Phạt vi phạm**
Phạt vi phạm là việc bên bị vi phạm yêu cầu bên vi phạm trả một khoản tiền phạt do vi phạm hợp đồng nếu trong hợp đồng có thoả thuận, trừ các trường hợp miễn trách nhiệm quy định tại Điều 294 của Luật này.

**Điều 301. Mức phạt vi phạm**
Mức phạt đối với vi phạm nghĩa vụ hợp đồng hoặc tổng mức phạt đối với nhiều vi phạm do các bên thoả thuận trong hợp đồng, nhưng không quá 8% giá trị phần nghĩa vụ hợp đồng bị vi phạm, trừ trường hợp quy định tại Điều 266 của Luật này.

**Điều 302. Bồi thường thiệt hại**
1. Bồi thường thiệt hại là việc bên vi phạm bồi thường những tổn thất do hành vi vi phạm hợp đồng gây ra cho bên bị vi phạm.
2. Giá trị bồi thường thiệt hại bao gồm giá trị tổn thất thực tế, trực tiếp mà bên bị vi phạm phải chịu do bên vi phạm gây ra và khoản lợi trực tiếp mà bên bị vi phạm đáng lẽ được hưởng nếu không có hành vi vi phạm.
`,
  "luat-xay-dung-2014": `# Luật Xây dựng 2014 (Sửa đổi, bổ sung 2020)
## Chương VIII. Hợp đồng xây dựng

**Điều 146. Thưởng, phạt hợp đồng xây dựng, bồi thường thiệt hại do vi phạm và giải quyết tranh chấp hợp đồng xây dựng**

1. Thưởng, phạt hợp đồng xây dựng phải được các bên thỏa thuận và ghi trong hợp đồng.

2. Đối với công trình xây dựng sử dụng vốn nhà nước, mức phạt hợp đồng không vượt quá 12% giá trị phần hợp đồng bị vi phạm. Ngoài mức phạt theo thỏa thuận, bên vi phạm hợp đồng còn phải bồi thường thiệt hại cho bên kia, bên thứ ba (nếu có) theo quy định của Luật này và pháp luật có liên quan.

3. Bên giao thầu phải bồi thường thiệt hại cho bên nhận thầu trong các trường hợp sau:
a) Chậm bàn giao mặt bằng xây dựng theo thỏa thuận trong hợp đồng làm thiệt hại cho bên nhận thầu;
...`,
"nghi-dinh-15-2020": `# Nghị định 15/2020/NĐ-CP
## Chương V. Vi phạm quy định về thông tin điện tử

**Điều 101. Vi phạm các quy định về trách nhiệm sử dụng dịch vụ mạng xã hội**
1. Phạt tiền từ 10.000.000 đồng đến 20.000.000 đồng đối với hành vi lợi dụng mạng xã hội để thực hiện một trong các hành vi sau:
a) Cung cấp, chia sẻ thông tin giả mạo, thông tin sai sự thật, xuyên tạc, vu khống, xúc phạm uy tín của cơ quan, tổ chức, danh dự, nhân phẩm của cá nhân;
b) Cung cấp, chia sẻ thông tin cổ súy các hủ tục, mê tín, dị đoan, dâm ô, đồi trụy, không phù hợp với thuần phong, mỹ tục của dân tộc;
c) Cung cấp, chia sẻ thông tin miêu tả tỉ mỉ hành động chém, giết, tai nạn, kinh dị, rùng rợn;
d) Cung cấp, chia sẻ thông tin bịa đặt, gây hoang mang trong Nhân dân, kích động bạo lực, tội ác, tệ nạn xã hội, đánh bạc hoặc phục vụ đánh bạc;
đ) Cung cấp, chia sẻ các tác phẩm báo chí, văn học, nghệ thuật, xuất bản phẩm mà không được sự đồng ý của chủ thể quyền sở hữu trí tuệ hoặc chưa được phép lưu hành hoặc đã có quyết định cấm lưu hành hoặc tịch thu;
e) Quảng cáo, tuyên truyền, chia sẻ thông tin về hàng hóa, dịch vụ bị cấm;
g) Cung cấp, chia sẻ hình ảnh bản đồ Việt Nam nhưng không thể hiện hoặc thể hiện không đúng chủ quyền quốc gia;
h) Cung cấp, chia sẻ đường dẫn đến thông tin trên mạng có nội dung bị cấm.
`
};

export const MOCK_REPLIES: Record<string, { content: string, citations: Citation[] }> = {
  "Mức phạt tối đa khi vi phạm hợp đồng thương mại năm 2026 là bao nhiêu?": {
    content: "Căn cứ theo quy định của pháp luật thương mại hiện hành, mức phạt vi phạm hợp đồng được quy định như sau:\n\n**1. Đối với hợp đồng thương mại nói chung:**\nMức phạt đối với vi phạm nghĩa vụ hợp đồng hoặc tổng mức phạt đối với nhiều vi phạm **không được vượt quá 8%** giá trị phần nghĩa vụ hợp đồng bị vi phạm.\n\n**2. Đối với hợp đồng trong lĩnh vực xây dựng (loại trừ):**\nRiêng đối với công trình xây dựng bằng vốn nhà nước, mức phạt vi phạm hợp đồng **không vượt quá 12%** giá trị phần hợp đồng bị vi phạm.\n\n**⚠️ Khuyến nghị cho Head of Legal:**\nKhi rà soát hợp đồng thương mại (không có yếu tố vốn nhà nước), nếu đối tác đề xuất mức phạt >8% (ví dụ 10%), anh/chị cần yêu cầu điều chỉnh giảm xuống tối đa 8%. Phần vượt quá 8% sẽ bị Tòa án tuyên vô hiệu khi có tranh chấp xảy ra.",
    citations: [
      {
        id: "c1",
        text: "Điều 301. Mức phạt vi phạm",
        documentName: "Luật Thương mại 2005 (Luật số: 36/2005/QH11)",
        status: "active",
        highlightString: "không quá 8% giá trị phần nghĩa vụ hợp đồng bị vi phạm",
        markdown: mockLegalDocs["luat-thuong-mai-2005"]
      },
      {
        id: "c2",
        text: "Khoản 2 Điều 146. Thưởng, phạt hợp đồng xây dựng",
        documentName: "Luật Xây dựng 2014 (Sửa đổi, bổ sung 2020)",
        status: "active",
        highlightString: "không vượt quá 12% giá trị phần hợp đồng bị vi phạm",
        markdown: mockLegalDocs["luat-xay-dung-2014"]
      }
    ]
  },
  "Rủi ro lao động M&A": {
      content: "Khi thực hiện sáp nhập, hợp nhất hoặc chia, tách doanh nghiệp (M&A), rủi ro lớn nhất liên quan đến lao động là việc kế thừa và giải quyết chế độ cho người lao động. Theo Bộ luật Lao động 2019:\n\n1. **Trách nhiệm của bên sử dụng lao động kế tiếp:** Trường hợp sáp nhập, hợp nhất, chia, tách doanh nghiệp, người sử dụng lao động kế tiếp có trách nhiệm tiếp tục sử dụng số lao động hiện có và tiến hành việc sửa đổi, bổ sung hợp đồng lao động.\n\n2. **Xây dựng Phương án sử dụng lao động:** Nếu không thể sử dụng hết số lao động hiện có, người sử dụng lao động kế tiếp có trách nhiệm xây dựng và thực hiện phương án sử dụng lao động theo quy định. Việc xây dựng phương án phải có sự tham gia của tổ chức đại diện người lao động tại cơ sở.\n\n3. **Nghĩa vụ trợ cấp mất việc làm:** Trường hợp phải chấm dứt hợp đồng lao động theo phương án sử dụng lao động, doanh nghiệp phải trả trợ cấp mất việc làm cho người lao động.\n\n**🔍 Rủi ro cốt lõi cần rà soát (Due Diligence):** Cần đánh giá kỹ Quỹ dự phòng trợ cấp mất việc làm của doanh nghiệp mục tiêu và chi phí tiềm ẩn nếu phải tái cơ cấu nhân sự sau M&A.",
      citations: [
          {
             id: "c3",
             text: "Điều 43. Nghĩa vụ của người sử dụng lao động trong trường hợp chia, tách, hợp nhất, sáp nhập",
             documentName: "Bộ luật Lao động 2019",
             status: "active",
             highlightString: "người sử dụng lao động kế tiếp có trách nhiệm tiếp tục sử dụng số lao động hiện có",
             markdown: `# Bộ luật Lao động 2019\n\n**Điều 43. Nghĩa vụ của người sử dụng lao động trong trường hợp chia, tách, hợp nhất, sáp nhập; bán, cho thuê, chuyển đổi loại hình doanh nghiệp; chuyển nhượng quyền sở hữu, quyền sử dụng tài sản của doanh nghiệp, hợp tác xã**\n\n1. Trường hợp chia, tách, hợp nhất, sáp nhập; bán, cho thuê, chuyển đổi loại hình doanh nghiệp; chuyển nhượng quyền sở hữu, quyền sử dụng tài sản của doanh nghiệp, hợp tác xã mà ảnh hưởng đến việc làm của nhiều người lao động thì người sử dụng lao động phải xây dựng phương án sử dụng lao động theo quy định tại Điều 44 của Bộ luật này.\n\n2. Người sử dụng lao động hiện tại và người sử dụng lao động kế tiếp có trách nhiệm thực hiện phương án sử dụng lao động đã được thông qua.\n\n3. Người lao động bị thôi việc thì được trả trợ cấp mất việc làm theo quy định tại Điều 47 của Bộ luật này.`
          }
      ]
  },
  "Tra cứu NĐ 15/2020": {
      content: "Theo Nghị định 15/2020/NĐ-CP về xử phạt vi phạm hành chính trong lĩnh vực bưu chính, viễn thông, tần số vô tuyến điện, công nghệ thông tin và giao dịch điện tử:\n\nĐối với hành vi lợi dụng mạng xã hội để cung cấp, chia sẻ thông tin giả mạo, thông tin sai sự thật, xuyên tạc, vu khống, xúc phạm uy tín của cơ quan, tổ chức, danh dự, nhân phẩm của cá nhân, mức phạt sẽ là **từ 10.000.000 đồng đến 20.000.000 đồng**.\n\n**⚠️ Lưu ý:** Đây là mức phạt đối với tổ chức. Mức phạt đối với cá nhân bằng 1/2 mức phạt đối với tổ chức (tức là từ 5.000.000 đồng đến 10.000.000 đồng).",
      citations: [
          {
              id: "c4",
              text: "Điểm a, Khoản 1, Điều 101",
              documentName: "Nghị định 15/2020/NĐ-CP",
              status: "partial",
              highlightString: "Cung cấp, chia sẻ thông tin giả mạo, thông tin sai sự thật, xuyên tạc",
              markdown: mockLegalDocs["nghi-dinh-15-2020"]
          }
      ]
  }
};
