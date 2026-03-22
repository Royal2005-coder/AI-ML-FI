import React from 'react';
import { Bot, Scale, Search, FileText, History, Settings, ChevronRight } from 'lucide-react';

interface SidebarProps {
  className?: string;
}

export function Sidebar({ className }: SidebarProps) {
  return (
    <div className={`flex flex-col h-full bg-slate-900 text-slate-300 border-r border-slate-800 ${className}`}>
      {/* Logo & Header */}
      <div className="p-4 border-b border-slate-800 flex items-center gap-3">
        <div className="bg-indigo-600 p-2 rounded-lg">
          <Scale className="w-5 h-5 text-white" />
        </div>
        <div>
          <h1 className="text-white font-semibold text-sm tracking-wide">LEGAL AI</h1>
          <p className="text-xs text-slate-500">Corporate Counsel Edition</p>
        </div>
      </div>

      {/* New Chat Button */}
      <div className="p-4">
        <button className="w-full bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg py-2.5 px-4 flex items-center justify-center gap-2 transition-colors text-sm font-medium">
          <Search className="w-4 h-4" />
          <span>Truy vấn mới</span>
        </button>
      </div>

      {/* Navigation / Features */}
      <nav className="flex-1 overflow-y-auto px-3 py-2 space-y-6">
        <div>
          <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3 px-3">Công cụ</h3>
          <ul className="space-y-1">
            <li>
              <button className="w-full flex items-center gap-3 px-3 py-2 text-sm text-indigo-400 bg-slate-800/50 rounded-lg">
                <Bot className="w-4 h-4" />
                <span>Trợ lý Tư vấn</span>
              </button>
            </li>
            <li>
              <button className="w-full flex items-center gap-3 px-3 py-2 text-sm hover:text-white hover:bg-slate-800 rounded-lg transition-colors">
                <FileText className="w-4 h-4" />
                <span>Rà soát Hợp đồng</span>
              </button>
            </li>
            <li>
              <button className="w-full flex items-center gap-3 px-3 py-2 text-sm hover:text-white hover:bg-slate-800 rounded-lg transition-colors">
                <Scale className="w-4 h-4" />
                <span>Tra cứu Hiệu lực</span>
              </button>
            </li>
          </ul>
        </div>

        <div>
          <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3 px-3">Lịch sử tra cứu</h3>
          <ul className="space-y-1">
            {['Rủi ro hợp đồng M&A 2024', 'Quy định sa thải người lao động', 'Nghị định 15/2020 phạt vi phạm', 'Thuế TNDN cho chi nhánh mới'].map((item, i) => (
              <li key={i}>
                <button className="w-full flex items-center justify-between px-3 py-2 text-sm hover:text-white hover:bg-slate-800 rounded-lg transition-colors text-left truncate">
                  <span className="truncate flex-1 pr-2">{item}</span>
                  <ChevronRight className="w-3 h-3 text-slate-600 flex-shrink-0" />
                </button>
              </li>
            ))}
          </ul>
        </div>
      </nav>

      {/* User / Settings Footer */}
      <div className="p-4 border-t border-slate-800">
        <button className="w-full flex items-center gap-3 px-3 py-2 text-sm hover:text-white hover:bg-slate-800 rounded-lg transition-colors">
          <Settings className="w-4 h-4" />
          <span>Cài đặt hệ thống</span>
        </button>
      </div>
    </div>
  );
}
