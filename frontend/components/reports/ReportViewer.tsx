import React from 'react';
import ReactMarkdown from 'react-markdown';
import { Download, FileText, Share2 } from 'lucide-react';
import SeverityBadge from './SeverityBadge';
import ImpactSummary from './ImpactSummary';

interface ReportViewerProps {
  reportData: {
    node: string;
    type: string;
    severity: string;
    blast_radius: number;
    report_markdown: string;
    score: number;
  };
  onExportPDF: () => void;
}

const ReportViewer: React.FC<ReportViewerProps> = ({ reportData, onExportPDF }) => {
  return (
    <div className="max-w-4xl mx-auto p-8 bg-slate-950 border border-slate-800 rounded-2xl shadow-2xl">
      <div className="flex justify-between items-start mb-8 border-b border-slate-800 pb-6">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <h1 className="text-3xl font-bold text-white">Impact Report</h1>
            <SeverityBadge severity={reportData.severity as any} />
          </div>
          <p className="text-slate-400">
            Analysis for <span className="text-blue-400 font-mono">{reportData.node}</span> ({reportData.type})
          </p>
        </div>
        
        <div className="flex gap-2">
          <button 
            onClick={onExportPDF}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg transition-colors text-sm font-medium"
          >
            <Download className="w-4 h-4" />
            Export PDF
          </button>
          <button className="p-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg transition-colors">
            <Share2 className="w-4 h-4" />
          </button>
        </div>
      </div>

      <ImpactSummary 
        blastRadius={reportData.blast_radius} 
        maxDepth={5} // Mock or calculate from data
        severity={reportData.severity}
      />

      <div className="prose prose-invert max-w-none prose-slate">
        <ReactMarkdown
          components={{
            h1: ({node, ...props}) => <h1 className="text-2xl font-bold text-white mt-8 mb-4 border-b border-slate-800 pb-2" {...props} />,
            h2: ({node, ...props}) => <h2 className="text-xl font-semibold text-blue-300 mt-6 mb-3" {...props} />,
            h3: ({node, ...props}) => <h3 className="text-lg font-medium text-slate-200 mt-4 mb-2" {...props} />,
            p: ({node, ...props}) => <p className="text-slate-300 leading-relaxed mb-4" {...props} />,
            ul: ({node, ...props}) => <ul className="list-disc pl-6 mb-4 space-y-2 text-slate-300" {...props} />,
            li: ({node, ...props}) => <li className="pl-1" {...props} />,
            strong: ({node, ...props}) => <strong className="text-white font-semibold" {...props} />,
          }}
        >
          {reportData.report_markdown}
        </ReactMarkdown>
      </div>
    </div>
  );
};

export default ReportViewer;
