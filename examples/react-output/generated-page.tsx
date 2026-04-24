/**
 * Generated Product Page - React + Tailwind
 * 
 * Design tokens used from tokens.md:
 * - Primary: #3b82f6
 * - Success: #10b981
 * - Danger: #ef4444
 * - Warning: #f59e0b
 * - Spacing: 4/8/16/24/32px
 * - Radius: 4/8/12px
 * - Font: system-ui
 */

import React, { useState } from 'react';

// Design tokens as constants (from tokens.md)
const tokens = {
  colors: {
    primary: '#3b82f6',
    primaryHover: '#2563eb',
    secondary: '#64748b',
    success: '#10b981',
    danger: '#ef4444',
    warning: '#f59e0b',
    bg: '#f8fafc',
    bgCard: '#ffffff',
    text: '#1e293b',
    textSecondary: '#64748b',
    border: '#e2e8f0',
  },
  spacing: { xs: '4px', sm: '8px', md: '16px', lg: '24px', xl: '32px' },
  radius: { sm: '4px', md: '8px', lg: '12px' },
};

// Button Component (from components.yaml)
interface ButtonProps {
  children: React.ReactNode;
  variant?: 'primary' | 'secondary' | 'danger';
  onClick?: () => void;
}

const Button: React.FC<ButtonProps> = ({ children, variant = 'primary', onClick }) => {
  const baseClasses = 'inline-flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all duration-150';
  const variants = {
    primary: 'bg-blue-500 text-white hover:bg-blue-600',
    secondary: 'bg-white text-gray-700 border border-gray-200 hover:bg-gray-50',
    danger: 'bg-red-500 text-white hover:bg-red-600',
  };
  
  return (
    <button 
      className={`${baseClasses} ${variants[variant]}`}
      onClick={onClick}
    >
      {children}
    </button>
  );
};

// Badge Component
interface BadgeProps {
  children: React.ReactNode;
  variant?: 'success' | 'warning' | 'primary';
}

const Badge: React.FC<BadgeProps> = ({ children, variant = 'success' }) => {
  const variants = {
    success: 'bg-green-100 text-green-800',
    warning: 'bg-yellow-100 text-yellow-800',
    primary: 'bg-blue-100 text-blue-800',
  };
  
  return (
    <span className={`inline-flex px-2 py-0.5 rounded text-xs font-medium ${variants[variant]}`}>
      {children}
    </span>
  );
};

// Avatar Component
interface AvatarProps {
  icon: string;
}

const Avatar: React.FC<AvatarProps> = ({ icon }) => (
  <div className="w-10 h-10 rounded-full bg-blue-500 text-white flex items-center justify-center text-sm font-semibold">
    {icon}
  </div>
);

// Input Component
interface InputProps {
  placeholder?: string;
  className?: string;
}

const Input: React.FC<InputProps> = ({ placeholder, className = '' }) => (
  <input 
    type="text" 
    placeholder={placeholder}
    className={`px-4 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 ${className}`}
  />
);

// Select Component
interface SelectProps {
  options: string[];
  className?: string;
}

const Select: React.FC<SelectProps> = ({ options, className = '' }) => (
  <select className={`px-4 py-2 border border-gray-200 rounded-lg text-sm ${className}`}>
    {options.map(opt => <option key={opt} value={opt}>{opt}</option>)}
  </select>
);

// Main Page Component
const ProductPage: React.FC = () => {
  const [products] = useState([
    { id: 1, name: 'iPhone 15 Pro', icon: '📱', category: '电子产品', price: '¥8999', stock: 128, status: '在售' },
    { id: 2, name: '运动T恤', icon: '👕', category: '服装', price: '¥199', stock: 256, status: '在售' },
    { id: 3, name: '有机苹果', icon: '🍎', category: '食品', price: '¥29', stock: 0, status: '缺货' },
  ]);

  return (
    <div className="min-h-screen bg-gray-50 font-sans">
      <div className="max-w-6xl mx-auto px-6 py-6">
        {/* Header */}
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-2xl font-semibold text-gray-800">产品管理</h1>
          <div className="flex gap-2">
            <Button variant="secondary">导出</Button>
            <Button variant="primary">+ 新建产品</Button>
          </div>
        </div>
        
        {/* Filter Bar */}
        <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
          <div className="flex flex-wrap gap-4 items-center">
            <Input placeholder="搜索产品名称..." className="min-w-[200px]" />
            <Select options={['全部分类', '电子产品', '服装', '食品']} className="min-w-[150px]" />
            <Select options={['全部状态', '在售', '缺货']} className="min-w-[150px]" />
            <Button variant="primary">筛选</Button>
          </div>
        </div>
        
        {/* Data Table */}
        <div className="bg-white rounded-xl shadow-sm p-6">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-100">
                <th className="text-left py-3 px-4 text-xs font-semibold text-gray-500 uppercase">产品</th>
                <th className="text-left py-3 px-4 text-xs font-semibold text-gray-500 uppercase">分类</th>
                <th className="text-left py-3 px-4 text-xs font-semibold text-gray-500 uppercase">价格</th>
                <th className="text-left py-3 px-4 text-xs font-semibold text-gray-500 uppercase">库存</th>
                <th className="text-left py-3 px-4 text-xs font-semibold text-gray-500 uppercase">状态</th>
                <th className="text-left py-3 px-4 text-xs font-semibold text-gray-500 uppercase">操作</th>
              </tr>
            </thead>
            <tbody>
              {products.map(product => (
                <tr key={product.id} className="border-b border-gray-50 hover:bg-gray-50/50">
                  <td className="py-3 px-4">
                    <div className="flex items-center gap-3">
                      <Avatar icon={product.icon} />
                      <span className="font-medium text-gray-800">{product.name}</span>
                    </div>
                  </td>
                  <td className="py-3 px-4">
                    <Badge variant="primary">{product.category}</Badge>
                  </td>
                  <td className="py-3 px-4 text-blue-500 font-semibold">{product.price}</td>
                  <td className="py-3 px-4">{product.stock}</td>
                  <td className="py-3 px-4">
                    <Badge variant={product.status === '在售' ? 'success' : 'warning'}>
                      {product.status}
                    </Badge>
                  </td>
                  <td className="py-3 px-4">
                    <div className="flex gap-2">
                      <Button variant="secondary" onClick={() => console.log('edit', product.id)}>
                        编辑
                      </Button>
                      <Button variant="danger" onClick={() => console.log('delete', product.id)}>
                        删除
                      </Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          
          {/* Pagination */}
          <div className="flex justify-between items-center mt-6 pt-4 border-t border-gray-100">
            <div className="text-sm text-gray-500">共 {products.length} 条记录</div>
            <div className="flex gap-1">
              <Button variant="secondary">上一页</Button>
              <Button variant="primary">1</Button>
              <Button variant="secondary">下一页</Button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProductPage;
