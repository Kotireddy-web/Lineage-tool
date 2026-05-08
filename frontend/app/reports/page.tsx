"use client";

import React, { useState, useEffect } from 'react';
import ReportViewer from '@/components/reports/ReportViewer';
import RecommendationPanel from '@/components/reports/RecommendationPanel';
import { Search, Loader2, AlertCircle } from 'lucide-react';
import { useSearchParams } from 'next/navigation';

export default function ReportsPage() {
  const searchParams = useSearchParams();
  const initialNode = searchParams.get('node') || '';
  
  const [nodeName, setNodeName] = useState(initialNode);
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (initialNode) {
      handleGenerateReport(initialNode);
    }
  }, [initialNode]);

  const handleGenerateReport = async (name: string = nodeName) => {
    if (!name) return;
    setLoading(true);
    setError(null);
    try {
      const response = await fetch('http://localhost:8000/api/ai/report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ node: nodeName, node_type: 'Table' }),
      });
      if (!response.ok) throw new Error('Failed to generate report');
      const data = await response.json();
      setReport(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleExportPDF = async () => {
    if (!nodeName) return;
    window.open(`http://localhost:8000/api/exports/pdf?node=${nodeName}`, '_blank');
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-200 p-8">
      <div className="max-w-6xl mx-auto">
        <div className="mb-12">
          <h1 className="text-4xl font-bold text-white mb-2">AI Intelligence Center</h1>
          <p className="text-slate-400">Generate on-demand impact reports and architectural analysis for your data ecosystem.</p>
        </div>

        <div className="flex gap-4 mb-12">
          <div className="flex-1 relative">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500 w-5 h-5" />
            <input 
              type="text" 
              placeholder="Enter table or column name (e.g. orders.customer_id)"
              className="w-full bg-slate-900 border border-slate-800 rounded-xl py-4 pl-12 pr-4 text-white focus:outline-none focus:ring-2 focus:ring-blue-600 transition-all"
              value={nodeName}
              onChange={(e) => setNodeName(e.target.value)}
            />
          </div>
          <button 
            onClick={() => handleGenerateReport()}
            disabled={loading || !nodeName}
            className="bg-blue-600 hover:bg-blue-500 disabled:bg-slate-800 text-white px-8 py-4 rounded-xl font-semibold transition-all flex items-center gap-2"
          >
            {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : 'Generate AI Report'}
          </button>
        </div>

        {error && (
          <div className="mb-8 p-4 bg-red-500/10 border border-red-500/50 rounded-xl flex items-center gap-3 text-red-400">
            <AlertCircle className="w-5 h-5" />
            {error}
          </div>
        )}

        {report ? (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <div className="lg:col-span-2">
              <ReportViewer reportData={report} onExportPDF={handleExportPDF} />
            </div>
            <div className="space-y-8">
              <RecommendationPanel recommendations={report.recommendations} />
              
              <div className="p-6 bg-slate-900/30 border border-slate-800 rounded-xl">
                <h3 className="text-lg font-semibold text-white mb-4">Downstream Impact</h3>
                <div className="space-y-2">
                  {report.affected_nodes.slice(0, 5).map((node: any, i: number) => (
                    <div key={i} className="text-sm text-slate-400 p-2 bg-slate-900/50 rounded border border-slate-800">
                      {node.name}
                    </div>
                  ))}
                  {report.affected_nodes.length > 5 && (
                    <div className="text-xs text-slate-500 text-center mt-2">
                      + {report.affected_nodes.length - 5} more systems
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        ) : !loading && (
          <div className="text-center py-24 border-2 border-dashed border-slate-800 rounded-3xl">
            <div className="bg-slate-900 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <Search className="w-8 h-8 text-slate-600" />
            </div>
            <h3 className="text-xl font-medium text-slate-400">No report generated yet</h3>
            <p className="text-slate-600">Enter a node name above to start the AI analysis.</p>
          </div>
        )}
      </div>
    </div>
  );
}
