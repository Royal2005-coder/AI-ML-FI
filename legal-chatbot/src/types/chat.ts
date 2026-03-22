export interface Citation {
  id: string;
  text: string; // The specific provision, e.g., "Điểm a, Khoản 1, Điều 5"
  documentName: string; // e.g., "Nghị định 15/2020/NĐ-CP"
  markdown: string; // The full markdown of the document or the chunk
  highlightString?: string; // Text to highlight in the markdown
  status: 'active' | 'expired' | 'partial';
}

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  citations?: Citation[];
  timestamp: Date;
}
