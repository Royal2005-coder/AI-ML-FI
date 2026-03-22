import React, { useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import { Bot, User, Link as LinkIcon, FileCheck2, AlertTriangle, Info } from 'lucide-react';
import { Message, Citation } from '@/types/chat';

interface ChatMessageProps {
  message: Message;
  onCitationClick: (citation: Citation) => void;
}

export function ChatMessage({ message, onCitationClick }: ChatMessageProps) {
  const isAssistant = message.role === 'assistant';

  return (
    <div className={`py-6 flex w-full ${isAssistant ? 'bg-slate-50' : 'bg-white'}`}>
      <div className="max-w-4xl mx-auto flex gap-6 w-full px-4 sm:px-6">
        {/* Avatar */}
        <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center mt-1 shadow-sm border ${
          isAssistant ? 'bg-indigo-600 text-white border-indigo-700' : 'bg-slate-200 text-slate-600 border-slate-300'
        }`}>
          {isAssistant ? <Bot className="w-5 h-5" /> : <User className="w-5 h-5" />}
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-baseline justify-between mb-2">
            <span className="font-semibold text-slate-900">
              {isAssistant ? 'Trợ lý Pháp lý' : 'Chuyên gia'}
            </span>
            <span className="text-xs text-slate-400">
              {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </span>
          </div>

          <div className="prose prose-slate max-w-none text-[15px] leading-relaxed prose-p:my-3 prose-headings:mb-3 prose-headings:mt-6 prose-li:my-1 text-slate-700">
            <ReactMarkdown>{message.content}</ReactMarkdown>
          </div>

          {/* Citations Footer */}
          {message.citations && message.citations.length > 0 && (
            <div className="mt-5 pt-4 border-t border-slate-200">
              <h4 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3 flex items-center gap-1.5">
                <LinkIcon className="w-3.5 h-3.5" />
                Căn cứ pháp lý ({message.citations.length})
              </h4>
              <div className="flex flex-wrap gap-2.5">
                {message.citations.map((citation) => (
                  <button
                    key={citation.id}
                    onClick={() => onCitationClick(citation)}
                    className="group flex flex-col items-start gap-1 bg-white border border-slate-200 hover:border-indigo-300 rounded-lg px-3.5 py-2.5 text-left transition-all hover:shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-1 max-w-sm"
                  >
                    <div className="flex items-center gap-2 w-full">
                      <span className="text-sm font-medium text-indigo-700 group-hover:text-indigo-800 break-words whitespace-normal leading-tight">
                        {citation.text}
                      </span>
                    </div>

                    <div className="flex items-center gap-2 mt-1 w-full justify-between">
                      <span className="text-xs text-slate-500 truncate max-w-[200px]" title={citation.documentName}>
                        {citation.documentName}
                      </span>
                      <StatusBadge status={citation.status} />
                    </div>
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function StatusBadge({ status }: { status: Citation['status'] }) {
  if (status === 'active') {
    return (
      <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-medium bg-emerald-50 text-emerald-700 border border-emerald-200">
        <FileCheck2 className="w-3 h-3" /> Hiệu lực
      </span>
    );
  }
  if (status === 'partial') {
    return (
      <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-medium bg-amber-50 text-amber-700 border border-amber-200">
        <Info className="w-3 h-3" /> Đổi 1 phần
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-medium bg-rose-50 text-rose-700 border border-rose-200">
      <AlertTriangle className="w-3 h-3" /> Hết hiệu lực
    </span>
  );
}
