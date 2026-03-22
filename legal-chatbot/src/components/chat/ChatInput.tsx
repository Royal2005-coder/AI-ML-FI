import React, { useState, useRef, useEffect } from 'react';
import { Send, Loader2, Sparkles, Paperclip, Mic } from 'lucide-react';

interface ChatInputProps {
  onSend: (message: string) => void;
  isLoading: boolean;
}

export function ChatInput({ onSend, isLoading }: ChatInputProps) {
  const [input, setInput] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`;
    }
  }, [input]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;
    onSend(input);
    setInput('');
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="bg-white border-t border-slate-200 p-4 shrink-0 shadow-[0_-10px_30px_-15px_rgba(0,0,0,0.05)] z-10">
      <div className="max-w-4xl mx-auto flex gap-4 w-full">
        {/* Suggestion Chips */}
        <div className="hidden lg:flex flex-col justify-end pb-2.5 w-1/4 pr-4 border-r border-slate-100">
          <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Gợi ý truy vấn</p>
          <div className="space-y-1.5 flex flex-col items-start">
             {['Rủi ro lao động M&A', 'Tra cứu NĐ 15/2020'].map((hint, i) => (
                <button
                  key={i}
                  onClick={() => setInput(hint)}
                  className="text-[13px] text-slate-600 hover:text-indigo-600 bg-slate-50 hover:bg-indigo-50 px-2.5 py-1.5 rounded-md border border-slate-200 hover:border-indigo-200 transition-colors w-full text-left truncate"
                >
                  {hint}
                </button>
             ))}
          </div>
        </div>

        <form onSubmit={handleSubmit} className="flex-1 relative bg-white border border-slate-300 rounded-xl shadow-sm focus-within:ring-2 focus-within:ring-indigo-500 focus-within:border-indigo-500 transition-all flex items-end">

          <button type="button" className="p-3 text-slate-400 hover:text-slate-600 transition-colors shrink-0">
            <Paperclip className="w-5 h-5" />
          </button>

          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Đặt câu hỏi pháp lý... (Nhấn Enter để gửi)"
            className="flex-1 max-h-[200px] min-h-[44px] py-3 px-1 resize-none bg-transparent outline-none text-slate-900 placeholder:text-slate-400 leading-relaxed text-[15px]"
            rows={1}
            disabled={isLoading}
          />

          <div className="flex items-center gap-1 p-2 shrink-0">
             <button type="button" className="p-2 text-slate-400 hover:text-slate-600 transition-colors">
              <Mic className="w-5 h-5" />
            </button>
            <button
              type="submit"
              disabled={!input.trim() || isLoading}
              className="p-2 rounded-lg bg-indigo-600 text-white hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors shadow-sm"
            >
              {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
            </button>
          </div>
        </form>
      </div>

      <div className="max-w-4xl mx-auto flex items-center justify-center gap-1.5 mt-3 text-xs text-slate-400">
        <Sparkles className="w-3 h-3 text-amber-500" />
        AI có thể mắc sai lầm. Vui lòng kiểm tra kỹ căn cứ pháp lý được trích dẫn gốc trước khi áp dụng.
      </div>
    </div>
  );
}
