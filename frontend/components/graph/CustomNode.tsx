import React, { memo } from 'react';
import { Handle, Position } from 'reactflow';
import { Database, Table, Columns, Zap } from 'lucide-react';

const CustomNode = ({ data }: any) => {
  const isTable = data.type === 'table';
  const isColumn = data.type === 'column';
  
  return (
    <div className={`px-4 py-3 shadow-xl rounded-lg border-2 transition-all ${
      data.isImpacted ? 'border-danger animate-pulse' : 'border-slate-700'
    } bg-surface min-w-[150px]`}>
      <Handle type="target" position={Position.Left} className="w-2 h-2 bg-primary" />
      
      <div className="flex items-center gap-2 mb-1">
        {isTable && <Table size={16} className="text-primary" />}
        {isColumn && <Columns size={16} className="text-secondary" />}
        {!isTable && !isColumn && <Zap size={16} className="text-accent" />}
        <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
          {data.type}
        </span>
      </div>
      
      <div className="font-semibold text-sm truncate">
        {data.label}
      </div>
      
      {data.table_ref && (
        <div className="text-[10px] text-slate-500 mt-1">
          In: {data.table_ref}
        </div>
      )}

      <Handle type="source" position={Position.Right} className="w-2 h-2 bg-primary" />
    </div>
  );
};

export default memo(CustomNode);
