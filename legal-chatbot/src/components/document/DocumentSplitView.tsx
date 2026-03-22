import React, { useEffect, useRef, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { X, ExternalLink, Minimize2, Maximize2, AlertTriangle, FileCheck2, Info } from 'lucide-react';
import { Citation } from '@/types/chat';
import clsx from 'clsx';
import { twMerge } from 'tailwind-merge';

interface DocumentSplitViewProps {
  citation: Citation | null;
  onClose: () => void;
  isOpen: boolean;
}

export function DocumentSplitView({ citation, onClose, isOpen }: DocumentSplitViewProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const contentRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (isOpen && citation?.highlightString && contentRef.current) {
      // Simulate finding the text and scrolling to it
      // In a real app with markdown rendering, you'd need a more robust way to find the exact DOM node
      // For this demo, we'll try to find text nodes containing the string

      const textToFind = citation.highlightString.trim();

      // Give ReactMarkdown a moment to render
      setTimeout(() => {
        if (!contentRef.current) return;

        const walker = document.createTreeWalker(contentRef.current, NodeFilter.SHOW_TEXT, null);
        let node;
        let foundNode = null;

        while ((node = walker.nextNode())) {
           if (node.nodeValue && node.nodeValue.includes(textToFind)) {
             foundNode = node;
             break;
           }
        }

        if (foundNode && foundNode.parentElement) {
          // Highlight it visually (hacky for demo purposes, normally you'd use a markdown plugin)
          const span = document.createElement('mark');
          span.className = 'bg-yellow-200 text-yellow-900 rounded-sm px-1 py-0.5 font-medium shadow-sm transition-all animate-pulse';
          span.textContent = foundNode.nodeValue || '';

          foundNode.parentElement.replaceChild(span, foundNode);

          span.scrollIntoView({ behavior: 'smooth', block: 'center' });

          // Remove pulse after a bit
          setTimeout(() => {
             span.classList.remove('animate-pulse');
          }, 3000);
        }
      }, 100);
    }
  }, [isOpen, citation]);


  if (!isOpen || !citation) return null;

  return (
    <div
      ref={containerRef}
      className={twMerge(
        clsx(
          "fixed right-0 top-0 bottom-0 bg-white border-l border-slate-200 shadow-2xl flex flex-col z-30 transition-all duration-300 ease-in-out transform",
          isExpanded ? "w-full md:w-[80vw]" : "w-full md:w-[45vw] lg:w-[40vw]",
          isOpen ? "translate-x-0" : "translate-x-full"
        )
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-slate-200 bg-slate-50/80 backdrop-blur-sm shrink-0">
        <div className="flex-1 min-w-0 pr-4">
          <div className="flex items-center gap-2 mb-1">
             <span className="text-xs font-medium uppercase tracking-wider text-slate-500">Văn bản pháp luật gốc</span>
             <StatusBadge status={citation.status} />
          </div>
          <h2 className="text-sm font-semibold text-slate-900 truncate" title={citation.documentName}>
            {citation.documentName}
          </h2>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="p-1.5 text-slate-400 hover:text-indigo-600 hover:bg-indigo-50 rounded-md transition-colors hidden md:block"
            title={isExpanded ? "Thu gọn" : "Mở rộng"}
          >
            {isExpanded ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
          </button>
          <a
            href="#"
            target="_blank"
            className="p-1.5 text-slate-400 hover:text-indigo-600 hover:bg-indigo-50 rounded-md transition-colors"
            title="Mở tab mới"
          >
            <ExternalLink className="w-4 h-4" />
          </a>
          <button
            onClick={onClose}
            className="p-1.5 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded-md transition-colors ml-2"
            title="Đóng"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
      </div>

      {/* Metadata Bar */}
       <div className="bg-indigo-50/50 border-b border-indigo-100 p-3 px-5 flex items-start gap-3 text-sm text-indigo-900 shrink-0">
         <Info className="w-5 h-5 text-indigo-500 shrink-0 mt-0.5" />
         <div>
            <p className="font-medium mb-0.5">Vị trí trích dẫn</p>
            <p className="text-indigo-700">{citation.text}</p>
         </div>
       </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-6 md:p-8 bg-white" ref={contentRef}>
        <div className="prose prose-slate max-w-none prose-headings:font-semibold prose-h1:text-2xl prose-h2:text-xl prose-h3:text-lg prose-p:text-[15px] prose-p:leading-relaxed text-slate-800 prose-a:text-indigo-600">
           {/* In a real app, this would be the FULL markdown of the document,
               and we'd highlight the specific chunk */}
           <ReactMarkdown>{citation.markdown}</ReactMarkdown>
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