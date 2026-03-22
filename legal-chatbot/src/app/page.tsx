"use client";

import React, { useState, useRef, useEffect } from "react";
import { Layout } from "@/components/layout/Layout";
import { ChatMessage } from "@/components/chat/ChatMessage";
import { ChatInput } from "@/components/chat/ChatInput";
import { DocumentSplitView } from "@/components/document/DocumentSplitView";
import { Message, Citation } from "@/types/chat";
import { Scale } from "lucide-react";
import { MOCK_REPLIES } from "@/lib/mockData";

// Mock Data representing a realistic legal consultation scenario for a Head of Legal
const INITIAL_MESSAGES: Message[] = [
  {
    id: "1",
    role: "assistant",
    content: "Chào chuyên gia. Tôi là **Trợ lý Pháp lý Doanh nghiệp (Corporate Legal AI)**. Hệ thống đã được đào tạo trên 518K văn bản pháp luật hiện hành và có khả năng truy xuất chính xác đến từng Điểm, Khoản, Điều.\n\nTôi có thể hỗ trợ anh/chị với các nghiệp vụ:\n1. **Đánh giá rủi ro pháp lý & Tuân thủ** (M&A, mở rộng ngành nghề, đầu tư).\n2. **Rà soát hợp đồng** (Phát hiện điều khoản trái luật, mức phạt vi phạm).\n3. **Tra cứu hiệu lực văn bản** (Cập nhật điểm mới, văn bản thay thế).\n\nAnh/chị cần hỗ trợ vấn đề gì hôm nay?",
    timestamp: new Date(Date.now() - 1000 * 60 * 5),
  },
];


export default function Home() {
  const [messages, setMessages] = useState<Message[]>(INITIAL_MESSAGES);
  const [isLoading, setIsLoading] = useState(false);
  const [activeCitation, setActiveCitation] = useState<Citation | null>(null);
  const [isSplitViewOpen, setIsSplitViewOpen] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (content: string) => {
    // Add user message
    const userMsg: Message = {
      id: Date.now().toString(),
      role: "user",
      content,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMsg]);
    setIsLoading(true);

    // Simulate network latency and processing time for a complex RAG query
    setTimeout(() => {
      // Find a mock reply or use a default one
      let replyData = MOCK_REPLIES[content];

      if (!replyData) {
          // Check for partial matches
          const matchKey = Object.keys(MOCK_REPLIES).find(k =>
              content.toLowerCase().includes(k.toLowerCase()) ||
              (k.toLowerCase().includes("hợp đồng") && content.toLowerCase().includes("hợp đồng")) ||
              (k.toLowerCase().includes("m&a") && content.toLowerCase().includes("m&a")) ||
              (k.toLowerCase().includes("15/2020") && content.toLowerCase().includes("15/2020"))
          );

          if (matchKey) {
             replyData = MOCK_REPLIES[matchKey];
          } else {
             replyData = {
                 content: "Tôi đã ghi nhận yêu cầu: **\"" + content + "\"**.\n\nSau khi rà soát cơ sở dữ liệu pháp luật hiện hành, để có thể tư vấn chính xác nhất, anh/chị vui lòng cung cấp thêm thông tin về ngữ cảnh cụ thể (ví dụ: lĩnh vực hoạt động của doanh nghiệp, loại hợp đồng, hoặc thời điểm giao kết).",
                 citations: []
             }
          }
      }

      const assistantMsg: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: replyData.content,
        citations: replyData.citations,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, assistantMsg]);
      setIsLoading(false);
    }, 1500); // 1.5s delay to simulate thinking
  };

  const handleCitationClick = (citation: Citation) => {
    setActiveCitation(citation);
    setIsSplitViewOpen(true);
  };

  return (
    <Layout>
      <div className="flex-1 flex flex-col h-full bg-slate-100/50">

        {/* Header (Mobile / Minimal) */}
        <header className="bg-white border-b border-slate-200 py-3 px-6 flex items-center justify-between shrink-0 shadow-sm z-10 lg:hidden">
            <div className="flex items-center gap-2">
                <Scale className="w-5 h-5 text-indigo-600" />
                <span className="font-semibold text-slate-800">Legal AI</span>
            </div>
        </header>

        {/* Chat Area */}
        <div className="flex-1 overflow-y-auto relative scroll-smooth flex flex-col transition-all duration-300">
           {messages.map((msg) => (
             <ChatMessage
               key={msg.id}
               message={msg}
               onCitationClick={handleCitationClick}
             />
           ))}
           {isLoading && (
              <div className="py-6 flex w-full bg-slate-50">
                <div className="max-w-4xl mx-auto flex gap-6 w-full px-4 sm:px-6">
                   <div className="flex-shrink-0 w-8 h-8 rounded-full bg-indigo-600 flex items-center justify-center mt-1 shadow-sm border border-indigo-700">
                      <Scale className="w-4 h-4 text-white animate-pulse" />
                   </div>
                   <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <span className="font-semibold text-slate-900">Trợ lý Pháp lý</span>
                      </div>
                      <div className="flex items-center gap-2 text-slate-500 text-sm">
                         <div className="flex gap-1">
                           <span className="w-1.5 h-1.5 bg-indigo-400 rounded-full animate-bounce [animation-delay:-0.3s]"></span>
                           <span className="w-1.5 h-1.5 bg-indigo-400 rounded-full animate-bounce [animation-delay:-0.15s]"></span>
                           <span className="w-1.5 h-1.5 bg-indigo-400 rounded-full animate-bounce"></span>
                         </div>
                         <span className="animate-pulse">Đang rà soát 518K văn bản và trích xuất căn cứ pháp lý...</span>
                      </div>
                   </div>
                </div>
              </div>
           )}
           <div ref={messagesEndRef} className="h-6 shrink-0" />
        </div>

        {/* Input Area */}
        <ChatInput onSend={handleSendMessage} isLoading={isLoading} />

        {/* Split View for Documents */}
        <DocumentSplitView
           isOpen={isSplitViewOpen}
           citation={activeCitation}
           onClose={() => setIsSplitViewOpen(false)}
        />

        {/* Overlay for mobile when split view is open */}
        {isSplitViewOpen && (
          <div
            className="fixed inset-0 bg-slate-900/20 backdrop-blur-sm z-20 md:hidden transition-opacity"
            onClick={() => setIsSplitViewOpen(false)}
          />
        )}
      </div>
    </Layout>
  );
}
