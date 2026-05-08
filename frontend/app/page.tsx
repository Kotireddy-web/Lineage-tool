"use client";

import React, { useState, useEffect, useRef } from 'react';
import GraphCanvas from '@/components/graph/GraphCanvas';
import { api } from '@/services/api';
import { Upload, Search, Info, AlertTriangle, Play, Loader2, FileText } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export default function Dashboard() {
  const [nodes, setNodes] = useState([]);
  const [edges, setEdges] = useState([]);
  const [selectedNode, setSelectedNode] = useState<any>(null);
  const [impactData, setImpactData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadSuccess, setUploadSuccess] = useState(false);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleUploadClick = () => {
    if (selectedFiles.length > 0) {
      handleFinalUpload();
    } else {
      fileInputRef.current?.click();
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;
    setSelectedFiles(Array.from(files));
  };

  const handleFinalUpload = async () => {
    if (selectedFiles.length === 0) return;

    setUploading(true);
    try {
      await api.uploadSql(selectedFiles);
      setSelectedFiles([]);
      setUploadSuccess(true);
      setTimeout(() => setUploadSuccess(false), 3000);
      fetchGraphData();
    } catch (error) {
      console.error("Upload failed", error);
    } finally {
      setUploading(true); // Keep spinner for a bit for feedback
      setTimeout(() => setUploading(false), 1000);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const fetchGraphData = async () => {
    setLoading(true);
    try {
      const data = await api.getGraph();
      setNodes(data.nodes);
      setEdges(data.edges);
    } catch (error) {
      console.error("Failed to fetch graph", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchGraphData();
  }, []);

  const handleNodeClick = (node: any) => {
    setSelectedNode(node);
    setImpactData(null);
  };

  const runImpactAnalysis = async () => {
    if (!selectedNode) return;
    setAnalyzing(true);
    try {
      const res = await api.analyzeImpact(selectedNode.data.label, selectedNode.type === 'column' ? 'Column' : 'Table');
      setImpactData(res);
      
      // Highlight nodes in the graph
      const affectedNames = res.summary.affected_nodes.map((n: any) => n.name);
      setNodes((prev: any) => prev.map((n: any) => ({
        ...n,
        data: {
          ...n.data,
          isImpacted: affectedNames.includes(n.data.label)
        }
      })));
    } catch (error) {
      console.error("Impact analysis failed", error);
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <main className="flex h-screen w-full bg-background overflow-hidden">
      {/* Sidebar - Navigation & Search */}
      <div className="w-80 border-r border-slate-800 flex flex-col p-4 gap-6 bg-slate-900/50">
        <div className="flex items-center gap-2 mb-4">
          <div className="w-10 h-10 bg-primary rounded-lg flex items-center justify-center font-bold text-xl">L</div>
          <div>
            <h1 className="font-bold text-lg leading-tight">LineageIQ</h1>
            <p className="text-xs text-slate-500 uppercase tracking-widest">Graph Engine</p>
          </div>
        </div>

        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" size={18} />
          <input 
            type="text" 
            placeholder="Search tables or columns..." 
            className="w-full bg-surface border border-slate-700 rounded-lg py-2 pl-10 pr-4 text-sm focus:outline-none focus:ring-2 focus:ring-primary"
          />
        </div>

        <div className="flex flex-col gap-2">
          <input 
            type="file" 
            ref={fileInputRef} 
            onChange={handleFileChange} 
            className="hidden" 
            multiple 
            accept=".sql"
          />
          <button 
            onClick={handleUploadClick} 
            disabled={uploading}
            className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors text-sm font-medium disabled:opacity-50 ${
              selectedFiles.length > 0 ? 'bg-primary hover:bg-primary/80 text-white' : 'bg-surface hover:bg-slate-700'
            }`}
          >
            {uploading ? (
              <Loader2 size={18} className="animate-spin" />
            ) : selectedFiles.length > 0 ? (
              <Upload size={18} />
            ) : (
              <Upload size={18} className="text-primary" />
            )}
            {selectedFiles.length > 0 ? `Upload ${selectedFiles.length} files` : 'Select SQL Files'}
          </button>
          
          {selectedFiles.length > 0 && !uploading && (
            <button 
              onClick={() => setSelectedFiles([])}
              className="text-xs text-red-500 hover:text-red-400 mt-[-4px] ml-4 text-left"
            >
              Clear selection
            </button>
          )}

          <button onClick={fetchGraphData} className="flex items-center gap-3 px-4 py-3 bg-surface hover:bg-slate-700 rounded-lg transition-colors text-sm font-medium">
            <Play size={18} className="text-secondary" />
            Sync Graph
          </button>
        </div>

        {uploadSuccess && (
          <motion.div 
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="p-3 bg-green-500/10 border border-green-500/50 rounded-lg text-xs text-green-400 flex items-center gap-2"
          >
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
            Upload successful! Graph synchronized.
          </motion.div>
        )}

        {/* Selected Node Details */}
        <AnimatePresence>
          {selectedNode && (
            <motion.div 
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="mt-auto bg-surface border border-slate-700 rounded-xl p-4 shadow-2xl"
            >
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="font-bold text-md">{selectedNode.data.label}</h3>
                  <span className="text-[10px] uppercase font-bold text-primary px-2 py-0.5 bg-primary/10 rounded">
                    {selectedNode.type}
                  </span>
                </div>
                <button onClick={() => setSelectedNode(null)} className="text-slate-500 hover:text-white">×</button>
              </div>

              <div className="space-y-3 text-xs mb-4">
                <div className="flex justify-between">
                  <span className="text-slate-500">ID</span>
                  <span className="font-mono">{selectedNode.id}</span>
                </div>
                {selectedNode.data.table_ref && (
                  <div className="flex justify-between">
                    <span className="text-slate-500">Table</span>
                    <span>{selectedNode.data.table_ref}</span>
                  </div>
                )}
              </div>

              <button 
                onClick={runImpactAnalysis}
                disabled={analyzing}
                className="w-full py-2 bg-primary hover:bg-blue-600 disabled:opacity-50 rounded-lg font-bold text-xs flex items-center justify-center gap-2 mb-2"
              >
                {analyzing ? <Loader2 className="animate-spin" size={14} /> : <AlertTriangle size={14} />}
                Run Impact Analysis
              </button>

              <button 
                onClick={() => window.location.href = `/reports?node=${selectedNode.data.label}`}
                className="w-full py-2 bg-purple-600 hover:bg-purple-500 rounded-lg font-bold text-xs flex items-center justify-center gap-2"
              >
                <FileText size={14} />
                Generate AI Report
              </button>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Main Content - Graph Canvas */}
      <div className="flex-1 relative p-4 flex flex-col gap-4">
        {loading && (
          <div className="absolute inset-0 z-50 bg-background/50 flex items-center justify-center backdrop-blur-sm">
            <div className="flex flex-col items-center gap-3">
              <Loader2 className="animate-spin text-primary" size={48} />
              <p className="font-medium text-slate-300">Loading Lineage Graph...</p>
            </div>
          </div>
        )}
        
        <div className="h-full relative">
          <GraphCanvas 
            initialNodes={nodes} 
            initialEdges={edges} 
            onNodeClick={handleNodeClick} 
          />

          {/* Impact Analysis Overlay */}
          <AnimatePresence>
            {impactData && (
              <motion.div 
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                className="absolute right-6 top-6 w-72 bg-surface/90 backdrop-blur-md border border-slate-700 rounded-xl p-5 shadow-2xl z-40"
              >
                <div className="flex items-center gap-2 mb-4 border-b border-slate-700 pb-3">
                  <AlertTriangle className="text-danger" size={20} />
                  <h2 className="font-bold text-lg">Impact Report</h2>
                </div>

                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-slate-400">Severity</span>
                    <span className={`px-3 py-1 rounded-full text-[10px] font-bold uppercase ${
                      impactData.summary.severity === 'Critical' ? 'bg-danger/20 text-danger' : 
                      impactData.summary.severity === 'High' ? 'bg-accent/20 text-accent' : 'bg-secondary/20 text-secondary'
                    }`}>
                      {impactData.summary.severity}
                    </span>
                  </div>

                  <div>
                    <span className="text-sm text-slate-400 block mb-2">Affected Systems ({impactData.summary.affected_count})</span>
                    <div className="max-h-48 overflow-y-auto space-y-2 pr-2 custom-scrollbar">
                      {impactData.summary.affected_nodes.map((n: any, i: number) => (
                        <div key={i} className="bg-slate-800/50 p-2 rounded border border-slate-700 text-xs flex justify-between items-center">
                          <span className="font-medium truncate">{n.name}</span>
                          <span className="text-[10px] text-slate-500 uppercase">{n.types[0]}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </main>
  );
}
