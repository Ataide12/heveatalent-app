import React, { useState, useEffect } from "react";
import axios from "axios";

// Simulated API URL - will be configured later
const API_URL = process.env.REACT_APP_BACKEND_URL || 'https://api-example.com';

// Main HeveaTalent App
function App() {
  const [user, setUser] = useState(null);
  const [activeTab, setActiveTab] = useState('home');

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-green-100">
      {/* Header */}
      <header className="hevea-bg text-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-white rounded-lg flex items-center justify-center">
                <span className="text-2xl font-bold text-green-800">🌳</span>
              </div>
              <div>
                <h1 className="text-2xl font-bold">HeveaTalent</h1>
                <p className="text-green-100 text-sm">Heveicultura Profissional</p>
              </div>
            </div>
            
            <nav className="hidden md:flex space-x-8">
              <button 
                onClick={() => setActiveTab('home')}
                className={`px-4 py-2 rounded-lg transition-colors ${
                  activeTab === 'home' ? 'bg-white text-green-800' : 'text-white hover:bg-green-700'
                }`}
              >
                Início
              </button>
              <button 
                onClick={() => setActiveTab('calendar')}
                className={`px-4 py-2 rounded-lg transition-colors ${
                  activeTab === 'calendar' ? 'bg-white text-green-800' : 'text-white hover:bg-green-700'
                }`}
              >
                📅 Calendário
              </button>
              <button 
                onClick={() => setActiveTab('marketplace')}
                className={`px-4 py-2 rounded-lg transition-colors ${
                  activeTab === 'marketplace' ? 'bg-white text-green-800' : 'text-white hover:bg-green-700'
                }`}
              >
                🛒 Marketplace
              </button>
              <button 
                onClick={() => setActiveTab('professionals')}
                className={`px-4 py-2 rounded-lg transition-colors ${
                  activeTab === 'professionals' ? 'bg-white text-green-800' : 'text-white hover:bg-green-700'
                }`}
              >
                👥 Profissionais
              </button>
            </nav>

            <div className="flex items-center space-x-4">
              {!user ? (
                <div className="space-x-2">
                  <button className="px-4 py-2 text-white border border-white rounded-lg hover:bg-white hover:text-green-800 transition-colors">
                    Entrar
                  </button>
                  <button className="px-4 py-2 bg-white text-green-800 rounded-lg hover:bg-green-50 transition-colors">
                    Cadastrar
                  </button>
                </div>
              ) : (
                <div className="flex items-center space-x-3">
                  <span className="text-white">Olá, {user.name}!</span>
                  <button 
                    onClick={() => setUser(null)}
                    className="px-4 py-2 text-white border border-white rounded-lg hover:bg-white hover:text-green-800 transition-colors"
                  >
                    Sair
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'home' && <HomeContent />}
        {activeTab === 'calendar' && <CalendarContent />}
        {activeTab === 'marketplace' && <MarketplaceContent />}
        {activeTab === 'professionals' && <ProfessionalsContent />}
      </main>

      {/* Footer */}
      <footer className="bg-gray-800 text-white py-8 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <h3 className="text-lg font-semibold mb-2">HeveaTalent</h3>
            <p className="text-gray-300 text-sm">
              Plataforma completa para heveicultura brasileira
            </p>
            <p className="text-gray-400 text-xs mt-4">
              © 2024 HeveaTalent. Todos os direitos reservados.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

// Home Content Component
const HomeContent = () => (
  <div className="space-y-12">
    {/* Hero Section */}
    <section className="text-center py-16">
      <h1 className="text-5xl font-bold text-gray-900 mb-6">
        Bem-vindo ao <span className="text-green-600">HeveaTalent</span>
      </h1>
      <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
        A plataforma mais completa para heveicultura brasileira. 
        Gerencie seu calendário de sangria, encontre profissionais qualificados 
        e negocie no marketplace agrícola.
      </p>
      <div className="flex justify-center space-x-4">
        <button className="hevea-button text-lg px-8 py-4">
          Começar Agora
        </button>
        <button className="px-8 py-4 border-2 border-green-600 text-green-600 rounded-lg font-semibold hover:bg-green-50 transition-colors">
          Saiba Mais
        </button>
      </div>
    </section>

    {/* Features Grid */}
    <section className="grid md:grid-cols-3 gap-8">
      <div className="hevea-card p-6 text-center">
        <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <span className="text-3xl">📅</span>
        </div>
        <h3 className="text-xl font-semibold mb-3">Calendário de Sangria</h3>
        <p className="text-gray-600">
          Registre e acompanhe sua produção diária com relatórios inteligentes e análises mensais.
        </p>
      </div>

      <div className="hevea-card p-6 text-center">
        <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <span className="text-3xl">👥</span>
        </div>
        <h3 className="text-xl font-semibold mb-3">Profissionais Qualificados</h3>
        <p className="text-gray-600">
          Encontre sangradores, gerentes e agrônomos especializados com sistema de avaliações.
        </p>
      </div>

      <div className="hevea-card p-6 text-center">
        <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <span className="text-3xl">🛒</span>
        </div>
        <h3 className="text-xl font-semibold mb-3">Marketplace Agrícola</h3>
        <p className="text-gray-600">
          Compre e venda equipamentos, insumos e propriedades diretamente com outros produtores.
        </p>
      </div>
    </section>
  </div>
);

// Calendar Content Component  
const CalendarContent = () => (
  <div className="hevea-card p-8">
    <h2 className="text-3xl font-bold text-gray-900 mb-6">📅 Calendário de Sangria</h2>
    <div className="bg-blue-50 p-6 rounded-lg border border-blue-200">
      <h3 className="text-lg font-semibold text-blue-900 mb-2">Em Desenvolvimento</h3>
      <p className="text-blue-700">
        O calendário de sangria com registros diários, relatórios mensais e análises 
        de produtividade estará disponível em breve. Cadastre-se para ser notificado!
      </p>
    </div>
  </div>
);

// Marketplace Content Component
const MarketplaceContent = () => (
  <div className="hevea-card p-8">
    <h2 className="text-3xl font-bold text-gray-900 mb-6">🛒 Marketplace Agrícola</h2>
    <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
      {['Propriedades', 'Equipamentos', 'Insumos', 'Defensivos', 'Maquinário', 'Outros'].map((category, index) => (
        <div key={index} className="p-6 border border-gray-200 rounded-lg hover:shadow-md transition-shadow">
          <h3 className="font-semibold text-lg mb-2">{category}</h3>
          <p className="text-gray-600 text-sm mb-4">
            Encontre os melhores produtos na categoria {category.toLowerCase()}.
          </p>
          <button className="w-full py-2 px-4 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors">
            Ver Produtos
          </button>
        </div>
      ))}
    </div>
  </div>
);

// Professionals Content Component
const ProfessionalsContent = () => (
  <div className="hevea-card p-8">
    <h2 className="text-3xl font-bold text-gray-900 mb-6">👥 Profissionais</h2>
    <div className="space-y-6">
      {[
        { name: 'João Silva', specialty: 'Sangrador Especialista', rating: 4.8, experience: '15 anos' },
        { name: 'Maria Santos', specialty: 'Gerente de Campo', rating: 4.9, experience: '12 anos' },
        { name: 'Dr. Carlos Mendes', specialty: 'Engenheiro Agrônomo', rating: 4.7, experience: '20 anos' }
      ].map((professional, index) => (
        <div key={index} className="p-6 border border-gray-200 rounded-lg">
          <div className="flex justify-between items-start">
            <div>
              <h3 className="font-semibold text-lg">{professional.name}</h3>
              <p className="text-green-600 font-medium">{professional.specialty}</p>
              <p className="text-gray-600 text-sm">{professional.experience} de experiência</p>
            </div>
            <div className="text-right">
              <div className="flex items-center space-x-1">
                <span className="text-yellow-400">⭐</span>
                <span className="font-semibold">{professional.rating}</span>
              </div>
              <button className="mt-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors">
                Contratar
              </button>
            </div>
          </div>
        </div>
      ))}
    </div>
  </div>
);

export default App;