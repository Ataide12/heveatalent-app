import React, { useState, useEffect } from "react";
import axios from "axios";
import { TodaysHabits } from "./TodaysHabits";
import { Button } from "./ui/button";
import { Users, LogOut } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const SimpleDashboard = ({ user }) => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [jobs, setJobs] = useState([]);
  const [myJobs, setMyJobs] = useState([]);

  // Logout function
  const handleLogout = () => {
    localStorage.removeItem('token');
    window.location.reload();
  };

  const fetchData = async () => {
    try {
      console.log("Fetching dashboard data...");
    } catch (error) {
      console.error("Error fetching data:", error);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 via-emerald-50 to-teal-50">
      {/* Header HeveaTalent */}
      <header className="bg-white/80 backdrop-blur-md border-b border-green-100 sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-green-600 rounded-lg flex items-center justify-center">
              <Users className="w-5 h-5 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-green-800">HeveaTalent</h1>
          </div>
          <div className="flex items-center space-x-4">
            <span className="text-sm text-gray-600">Olá, {user.name}</span>
            <Button 
              variant="outline" 
              size="sm" 
              onClick={handleLogout}
              className="flex items-center gap-2"
            >
              <LogOut className="w-4 h-4" />
              Sair
            </Button>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        {/* Welcome Message */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-green-800 mb-2">
            Bem-vindo, {user.name}!
          </h1>
          <p className="text-gray-600">
            {user.user_type === 'employer' ? 'Gerencie seus funcionários e propriedades' : 'Encontre oportunidades de trabalho'}
          </p>
        </div>

        {/* Atividades de hoje */}
        <div className="mb-8">
          <TodaysHabits user={user} />
        </div>

        {/* Quick Actions - FUNCIONAIS */}
        <div className="bg-white rounded-xl shadow-sm border border-green-100 p-4 md:p-6 mb-8">
          <h2 className="text-lg font-semibold mb-4 text-green-800">
            🎯 Ações Rápidas
          </h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4">
            <button 
              onClick={() => setActiveTab('calendar')}
              className="bg-green-600 text-white p-3 md:p-4 rounded-xl text-center hover:bg-green-700 active:bg-green-800 transition-colors touch-manipulation"
            >
              <div className="text-xl md:text-2xl mb-1 md:mb-2">🔪</div>
              <div className="text-xs md:text-sm font-medium">Sangria Hoje</div>
            </button>
            
            <button 
              onClick={() => setActiveTab('marketplace')}
              className="bg-green-600 text-white p-3 md:p-4 rounded-xl text-center hover:bg-green-700 active:bg-green-800 transition-colors touch-manipulation"
            >
              <div className="text-xl md:text-2xl mb-1 md:mb-2">➕</div>
              <div className="text-xs md:text-sm font-medium">Novo Anúncio</div>
            </button>
            
            <button 
              onClick={() => setActiveTab('calendar')}
              className="bg-white border border-green-200 text-green-700 p-3 md:p-4 rounded-xl text-center hover:bg-green-50 active:bg-green-100 transition-colors touch-manipulation"
            >
              <div className="text-xl md:text-2xl mb-1 md:mb-2">📊</div>
              <div className="text-xs md:text-sm font-medium">Ver Relatórios</div>
            </button>
            
            <button 
              onClick={() => setActiveTab('plans')}
              className="bg-yellow-500 text-white p-3 md:p-4 rounded-xl text-center hover:bg-yellow-600 active:bg-yellow-700 transition-colors touch-manipulation"
            >
              <div className="text-xl md:text-2xl mb-1 md:mb-2">⭐</div>
              <div className="text-xs md:text-sm font-medium">Ver Planos</div>
            </button>
          </div>
        </div>

        {/* Navigation Tabs - FUNCIONAIS */}
        <div className="w-full mb-6">
          <div className="bg-white rounded-lg shadow-sm border p-2">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
              <button
                onClick={() => setActiveTab('jobs')}
                className={`flex flex-col items-center justify-center p-4 rounded-lg transition-all touch-manipulation ${
                  activeTab === 'jobs' 
                    ? 'bg-green-100 text-green-700 border border-green-200 shadow-sm' 
                    : 'bg-gray-50 text-gray-600 hover:bg-gray-100 active:bg-gray-200'
                }`}
              >
                <div className="text-2xl mb-1">💼</div>
                <div className="text-xs font-semibold">Empregos</div>
              </button>
              
              <button
                onClick={() => setActiveTab('marketplace')}
                className={`flex flex-col items-center justify-center p-4 rounded-lg transition-all touch-manipulation ${
                  activeTab === 'marketplace' 
                    ? 'bg-green-100 text-green-700 border border-green-200 shadow-sm' 
                    : 'bg-gray-50 text-gray-600 hover:bg-gray-100 active:bg-gray-200'
                }`}
              >
                <div className="text-2xl mb-1">🛒</div>
                <div className="text-xs font-semibold">Marketplace</div>
              </button>
              
              <button
                onClick={() => setActiveTab('calendar')}
                className={`flex flex-col items-center justify-center p-4 rounded-lg transition-all touch-manipulation ${
                  activeTab === 'calendar' 
                    ? 'bg-green-100 text-green-700 border border-green-200 shadow-sm' 
                    : 'bg-gray-50 text-gray-600 hover:bg-gray-100 active:bg-gray-200'
                }`}
              >
                <div className="text-2xl mb-1">📅</div>
                <div className="text-xs font-semibold">Calendário</div>
              </button>
              
              <button
                onClick={() => setActiveTab('plans')}
                className={`flex flex-col items-center justify-center p-4 rounded-lg transition-all touch-manipulation ${
                  activeTab === 'plans' 
                    ? 'bg-green-100 text-green-700 border border-green-200 shadow-sm' 
                    : 'bg-gray-50 text-gray-600 hover:bg-gray-100 active:bg-gray-200'
                }`}
              >
                <div className="text-2xl mb-1">💎</div>
                <div className="text-xs font-semibold">Planos</div>
              </button>
            </div>
          </div>
        </div>

        {/* Tab Content */}
        <div className="bg-white rounded-xl shadow-sm border p-6">
          {activeTab === 'dashboard' && (
            <div>
              <h3 className="text-xl font-semibold mb-4">Dashboard Principal</h3>
              <p className="text-gray-600 mb-4">Bem-vindo ao HeveaTalent! Use as abas acima para navegar.</p>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-green-50 p-4 rounded-lg">
                  <h4 className="font-semibold text-green-800">📋 Central de Empregos</h4>
                  <p className="text-sm text-gray-600 mt-2">Publique vagas ou encontre trabalho</p>
                </div>
                <div className="bg-blue-50 p-4 rounded-lg">
                  <h4 className="font-semibold text-blue-800">🛒 Marketplace</h4>
                  <p className="text-sm text-gray-600 mt-2">Compre e venda produtos</p>
                </div>
                <div className="bg-orange-50 p-4 rounded-lg">
                  <h4 className="font-semibold text-orange-800">📅 Calendário</h4>
                  <p className="text-sm text-gray-600 mt-2">Gerencie atividades de sangria</p>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'jobs' && (
            <div>
              <h3 className="text-xl font-semibold mb-4">💼 Central de Empregos</h3>
              <p className="text-gray-600 mb-4">
                {user.user_type === 'employer' 
                  ? 'Publique vagas e encontre profissionais qualificados' 
                  : 'Encontre oportunidades de trabalho na área de heveicultura'
                }
              </p>
              <div className="bg-gray-50 p-8 rounded-lg text-center">
                <div className="text-4xl mb-4">🚧</div>
                <p className="text-gray-500">Funcionalidade em desenvolvimento</p>
              </div>
            </div>
          )}

          {activeTab === 'marketplace' && (
            <div>
              <h3 className="text-xl font-semibold mb-4">🛒 Marketplace</h3>
              <p className="text-gray-600 mb-4">Compre e venda produtos relacionados à heveicultura</p>
              <div className="bg-gray-50 p-8 rounded-lg text-center">
                <div className="text-4xl mb-4">🚧</div>
                <p className="text-gray-500">Funcionalidade em desenvolvimento</p>
              </div>
            </div>
          )}

          {activeTab === 'calendar' && (
            <div>
              <h3 className="text-xl font-semibold mb-4">📅 Calendário de Sangria</h3>
              <p className="text-gray-600 mb-4">Gerencie suas atividades diárias de heveicultura</p>
              <div className="bg-gray-50 p-8 rounded-lg text-center">
                <div className="text-4xl mb-4">🚧</div>
                <p className="text-gray-500">Funcionalidade em desenvolvimento</p>
              </div>
            </div>
          )}

          {activeTab === 'plans' && (
            <div>
              <h3 className="text-xl font-semibold mb-4">💎 Planos e Assinaturas</h3>
              <p className="text-gray-600 mb-4">Escolha o plano ideal para suas necessidades</p>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="border rounded-lg p-4">
                  <h4 className="font-semibold text-lg mb-2">Básico</h4>
                  <p className="text-2xl font-bold text-green-600 mb-4">Grátis</p>
                  <ul className="text-sm text-gray-600 space-y-2">
                    <li>✅ Publicar 1 anúncio</li>
                    <li>✅ Calendário básico</li>
                    <li>❌ Anúncios destacados</li>
                  </ul>
                </div>
                <div className="border-2 border-green-500 rounded-lg p-4 relative">
                  <div className="absolute -top-3 left-1/2 transform -translate-x-1/2 bg-green-500 text-white px-3 py-1 rounded-full text-xs">
                    Popular
                  </div>
                  <h4 className="font-semibold text-lg mb-2">Profissional</h4>
                  <p className="text-2xl font-bold text-green-600 mb-4">R$ 29,90/mês</p>
                  <ul className="text-sm text-gray-600 space-y-2">
                    <li>✅ Anúncios ilimitados</li>
                    <li>✅ Calendário avançado</li>
                    <li>✅ 3 anúncios destacados</li>
                  </ul>
                </div>
                <div className="border rounded-lg p-4">
                  <h4 className="font-semibold text-lg mb-2">Premium</h4>
                  <p className="text-2xl font-bold text-green-600 mb-4">R$ 59,90/mês</p>
                  <ul className="text-sm text-gray-600 space-y-2">
                    <li>✅ Tudo do Profissional</li>
                    <li>✅ Relatórios avançados</li>
                    <li>✅ Suporte prioritário</li>
                  </ul>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default SimpleDashboard;