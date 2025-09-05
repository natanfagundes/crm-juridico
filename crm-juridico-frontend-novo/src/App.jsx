import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Label } from '@/components/ui/label.jsx'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs.jsx'
import { 
  Users, 
  UserCheck, 
  FileText, 
  DollarSign, 
  UserPlus, 
  MessageSquare,
  Calendar,
  Settings,
  Moon,
  Sun,
  LogOut,
  Plus,
  Search,
  Eye,
  Edit,
  Trash2
} from 'lucide-react'
import './App.css'

const API_BASE_URL = 'http://localhost:5000/api'

function App() {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [darkMode, setDarkMode] = useState(false)
  const [activeTab, setActiveTab] = useState('dashboard')
  const [dashboardStats, setDashboardStats] = useState({})
  const [clientes, setClientes] = useState([])
  const [leads, setLeads] = useState([])
  const [processos, setProcessos] = useState([])
  const [honorarios, setHonorarios] = useState([])

  // Estados de login
  const [loginData, setLoginData] = useState({ email: '', password: '' })
  const [loginError, setLoginError] = useState('')

  useEffect(() => {
    checkAuth()
    loadDashboardStats()
  }, [])

  const checkAuth = async () => {
    const token = localStorage.getItem('token')
    if (token) {
      try {
        const response = await fetch(`${API_BASE_URL}/auth/me`, {
          headers: { 'Authorization': `Bearer ${token}` }
        })
        if (response.ok) {
          const data = await response.json()
          setUser(data.data)
        } else {
          localStorage.removeItem('token')
        }
      } catch (error) {
        console.error('Erro ao verificar autenticação:', error)
        localStorage.removeItem('token')
      }
    }
    setLoading(false)
  }

  const handleLogin = async (e) => {
    e.preventDefault()
    setLoginError('')
    
    try {
      const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(loginData)
      })
      
      const data = await response.json()
      
      if (data.success) {
        localStorage.setItem('token', data.data.token)
        setUser(data.data.user)
        loadDashboardStats()
      } else {
        setLoginError(data.message)
      }
    } catch (error) {
      setLoginError('Erro ao conectar com o servidor')
    }
  }

  const handleLogout = () => {
    localStorage.removeItem('token')
    setUser(null)
    setActiveTab('dashboard')
  }

  const loadDashboardStats = async () => {
    try {
      const token = localStorage.getItem('token')
      const response = await fetch(`${API_BASE_URL}/dashboard/stats`, {
        headers: { 'Authorization': `Bearer ${token}` }
      })
      if (response.ok) {
        const data = await response.json()
        setDashboardStats(data.data)
      }
    } catch (error) {
      console.error('Erro ao carregar estatísticas:', error)
    }
  }

  const loadClientes = async () => {
    try {
      const token = localStorage.getItem('token')
      const response = await fetch(`${API_BASE_URL}/clientes`, {
        headers: { 'Authorization': `Bearer ${token}` }
      })
      if (response.ok) {
        const data = await response.json()
        setClientes(data.data.clientes)
      }
    } catch (error) {
      console.error('Erro ao carregar clientes:', error)
    }
  }

  const useDemoCredentials = () => {
    setLoginData({ email: 'admin@crm.com', password: 'admin123' })
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p>Carregando...</p>
        </div>
      </div>
    )
  }

  if (!user) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <CardTitle className="text-2xl font-bold text-gray-900">
              CRM Jurídico Pro
            </CardTitle>
            <p className="text-gray-600">Faça login para acessar o sistema</p>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleLogin} className="space-y-4">
              <div>
                <Label htmlFor="email">Email</Label>
                <Input
                  id="email"
                  type="email"
                  value={loginData.email}
                  onChange={(e) => setLoginData({...loginData, email: e.target.value})}
                  placeholder="seu@email.com"
                  required
                />
              </div>
              <div>
                <Label htmlFor="password">Senha</Label>
                <Input
                  id="password"
                  type="password"
                  value={loginData.password}
                  onChange={(e) => setLoginData({...loginData, password: e.target.value})}
                  placeholder="Sua senha"
                  required
                />
              </div>
              {loginError && (
                <div className="text-red-600 text-sm">{loginError}</div>
              )}
              <Button type="submit" className="w-full">
                Entrar
              </Button>
              <Button 
                type="button" 
                variant="outline" 
                className="w-full"
                onClick={useDemoCredentials}
              >
                Usar Conta Demo
              </Button>
            </form>
            <div className="mt-4 p-3 bg-blue-50 rounded-lg">
              <p className="text-sm text-blue-800 font-medium">Conta Demo:</p>
              <p className="text-sm text-blue-600">Email: admin@crm.com</p>
              <p className="text-sm text-blue-600">Senha: admin123</p>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className={`min-h-screen ${darkMode ? 'dark' : ''}`}>
      <div className="bg-background text-foreground">
        {/* Header */}
        <header className="border-b bg-card">
          <div className="flex items-center justify-between px-6 py-4">
            <div className="flex items-center space-x-4">
              <h1 className="text-2xl font-bold text-primary">CRM Jurídico Pro</h1>
            </div>
            <div className="flex items-center space-x-4">
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setDarkMode(!darkMode)}
              >
                {darkMode ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
              </Button>
              <div className="text-sm">
                <p className="font-medium">{user.nome}</p>
                <p className="text-muted-foreground">{user.cargo}</p>
              </div>
              <Button variant="ghost" size="sm" onClick={handleLogout}>
                <LogOut className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <div className="flex">
          {/* Sidebar */}
          <aside className="w-64 border-r bg-card min-h-screen">
            <nav className="p-4">
              <Tabs value={activeTab} onValueChange={setActiveTab} orientation="vertical">
                <TabsList className="grid w-full grid-cols-1 gap-2 h-auto bg-transparent">
                  <TabsTrigger value="dashboard" className="justify-start">
                    <FileText className="h-4 w-4 mr-2" />
                    Dashboard
                  </TabsTrigger>
                  <TabsTrigger value="clientes" className="justify-start">
                    <Users className="h-4 w-4 mr-2" />
                    Clientes
                  </TabsTrigger>
                  <TabsTrigger value="whatsapp" className="justify-start">
                    <MessageSquare className="h-4 w-4 mr-2" />
                    WhatsApp
                  </TabsTrigger>
                  <TabsTrigger value="processos" className="justify-start">
                    <FileText className="h-4 w-4 mr-2" />
                    Processos
                  </TabsTrigger>
                  <TabsTrigger value="financeiro" className="justify-start">
                    <DollarSign className="h-4 w-4 mr-2" />
                    Financeiro
                  </TabsTrigger>
                  <TabsTrigger value="indicar" className="justify-start">
                    <UserPlus className="h-4 w-4 mr-2" />
                    Indicar
                  </TabsTrigger>
                  <TabsTrigger value="vouchers" className="justify-start">
                    <UserCheck className="h-4 w-4 mr-2" />
                    Vouchers
                  </TabsTrigger>
                  <TabsTrigger value="agenda" className="justify-start">
                    <Calendar className="h-4 w-4 mr-2" />
                    Agenda
                  </TabsTrigger>
                  <TabsTrigger value="config" className="justify-start">
                    <Settings className="h-4 w-4 mr-2" />
                    Config
                  </TabsTrigger>
                </TabsList>
              </Tabs>
            </nav>
          </aside>

          {/* Content Area */}
          <main className="flex-1 p-6">
            <Tabs value={activeTab} onValueChange={setActiveTab}>
              {/* Dashboard */}
              <TabsContent value="dashboard">
                <div className="space-y-6">
                  <div className="flex items-center justify-between">
                    <h2 className="text-3xl font-bold">Dashboard</h2>
                  </div>
                  
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                    <Card>
                      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Total Clientes</CardTitle>
                        <Users className="h-4 w-4 text-muted-foreground" />
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold">{dashboardStats.clientes?.total || 0}</div>
                        <p className="text-xs text-muted-foreground">
                          +{dashboardStats.clientes?.crescimento_mensal || 0}% este mês
                        </p>
                      </CardContent>
                    </Card>

                    <Card>
                      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Leads em Andamento</CardTitle>
                        <UserCheck className="h-4 w-4 text-muted-foreground" />
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold">{dashboardStats.leads?.em_andamento || 0}</div>
                        <p className="text-xs text-muted-foreground">
                          de {dashboardStats.leads?.total || 0} totais
                        </p>
                      </CardContent>
                    </Card>

                    <Card>
                      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Processos Ativos</CardTitle>
                        <FileText className="h-4 w-4 text-muted-foreground" />
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold">{dashboardStats.processos?.ativos || 0}</div>
                        <p className="text-xs text-muted-foreground">
                          {dashboardStats.processos?.prazos_proximos || 0} prazos próximos
                        </p>
                      </CardContent>
                    </Card>

                    <Card>
                      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Honorários Pendentes</CardTitle>
                        <DollarSign className="h-4 w-4 text-muted-foreground" />
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold">
                          R$ {(dashboardStats.financeiro?.honorarios_pendentes || 0).toLocaleString('pt-BR')}
                        </div>
                        <p className="text-xs text-muted-foreground">
                          R$ {(dashboardStats.financeiro?.honorarios_pagos || 0).toLocaleString('pt-BR')} pagos
                        </p>
                      </CardContent>
                    </Card>
                  </div>

                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    <Card>
                      <CardHeader>
                        <CardTitle>Ações Rápidas</CardTitle>
                      </CardHeader>
                      <CardContent className="space-y-3">
                        <Button className="w-full justify-start">
                          <Plus className="h-4 w-4 mr-2" />
                          Novo Cliente
                        </Button>
                        <Button className="w-full justify-start" variant="outline">
                          <Plus className="h-4 w-4 mr-2" />
                          Novo Lead
                        </Button>
                        <Button className="w-full justify-start" variant="outline">
                          <Plus className="h-4 w-4 mr-2" />
                          Novo Processo
                        </Button>
                        <Button className="w-full justify-start" variant="outline">
                          <Plus className="h-4 w-4 mr-2" />
                          Novo Honorário
                        </Button>
                      </CardContent>
                    </Card>

                    <Card>
                      <CardHeader>
                        <CardTitle>Alertas Importantes</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-3">
                          <div className="flex items-center space-x-2">
                            <Badge variant="destructive">Urgente</Badge>
                            <span className="text-sm">2 prazos vencendo hoje</span>
                          </div>
                          <div className="flex items-center space-x-2">
                            <Badge variant="secondary">Atenção</Badge>
                            <span className="text-sm">5 honorários em atraso</span>
                          </div>
                          <div className="flex items-center space-x-2">
                            <Badge variant="outline">Info</Badge>
                            <span className="text-sm">3 leads sem interação há 7 dias</span>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  </div>
                </div>
              </TabsContent>

              {/* Clientes */}
              <TabsContent value="clientes">
                <div className="space-y-6">
                  <div className="flex items-center justify-between">
                    <h2 className="text-3xl font-bold">Clientes</h2>
                    <Button>
                      <Plus className="h-4 w-4 mr-2" />
                      Novo Cliente
                    </Button>
                  </div>
                  
                  <Card>
                    <CardHeader>
                      <div className="flex items-center space-x-2">
                        <Search className="h-4 w-4" />
                        <Input placeholder="Buscar clientes..." className="max-w-sm" />
                      </div>
                    </CardHeader>
                    <CardContent>
                      <div className="text-center py-8 text-muted-foreground">
                        <Users className="h-12 w-12 mx-auto mb-4 opacity-50" />
                        <p>Nenhum cliente encontrado</p>
                        <p className="text-sm">Clique em "Novo Cliente" para começar</p>
                      </div>
                    </CardContent>
                  </Card>
                </div>
              </TabsContent>

              {/* WhatsApp */}
              <TabsContent value="whatsapp">
                <div className="space-y-6">
                  <div className="flex items-center justify-between">
                    <h2 className="text-3xl font-bold">WhatsApp</h2>
                    <Button>
                      <MessageSquare className="h-4 w-4 mr-2" />
                      Conectar WhatsApp
                    </Button>
                  </div>
                  
                  <Card>
                    <CardHeader>
                      <CardTitle>Status da Conexão</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-center py-8">
                        <MessageSquare className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
                        <p className="text-lg font-medium">WhatsApp não conectado</p>
                        <p className="text-muted-foreground mb-4">
                          Conecte seu WhatsApp para gerenciar leads
                        </p>
                        <Button>Conectar Agora</Button>
                      </div>
                    </CardContent>
                  </Card>
                </div>
              </TabsContent>

              {/* Outras abas com conteúdo similar */}
              <TabsContent value="processos">
                <div className="space-y-6">
                  <h2 className="text-3xl font-bold">Processos Jurídicos</h2>
                  <Card>
                    <CardContent className="text-center py-8">
                      <FileText className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
                      <p>Nenhum processo cadastrado</p>
                    </CardContent>
                  </Card>
                </div>
              </TabsContent>

              <TabsContent value="financeiro">
                <div className="space-y-6">
                  <h2 className="text-3xl font-bold">Controle Financeiro</h2>
                  <Card>
                    <CardContent className="text-center py-8">
                      <DollarSign className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
                      <p>Nenhum honorário cadastrado</p>
                    </CardContent>
                  </Card>
                </div>
              </TabsContent>

              <TabsContent value="indicar">
                <div className="space-y-6">
                  <h2 className="text-3xl font-bold">Sistema de Indicações</h2>
                  <Card>
                    <CardContent className="text-center py-8">
                      <UserPlus className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
                      <p>Nenhuma indicação cadastrada</p>
                    </CardContent>
                  </Card>
                </div>
              </TabsContent>

              <TabsContent value="vouchers">
                <div className="space-y-6">
                  <h2 className="text-3xl font-bold">Links e Vouchers</h2>
                  <Card>
                    <CardContent className="text-center py-8">
                      <UserCheck className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
                      <p>Nenhum voucher criado</p>
                    </CardContent>
                  </Card>
                </div>
              </TabsContent>

              <TabsContent value="agenda">
                <div className="space-y-6">
                  <h2 className="text-3xl font-bold">Agenda Integrada</h2>
                  <Card>
                    <CardContent className="text-center py-8">
                      <Calendar className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
                      <p>Agenda não configurada</p>
                      <p className="text-sm text-muted-foreground mb-4">
                        Integre com Google Calendar ou Microsoft Calendar
                      </p>
                      <Button>Configurar Agenda</Button>
                    </CardContent>
                  </Card>
                </div>
              </TabsContent>

              <TabsContent value="config">
                <div className="space-y-6">
                  <h2 className="text-3xl font-bold">Configurações</h2>
                  
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    <Card>
                      <CardHeader>
                        <CardTitle>Aparência</CardTitle>
                      </CardHeader>
                      <CardContent className="space-y-4">
                        <div className="flex items-center justify-between">
                          <Label>Modo Noturno</Label>
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => setDarkMode(!darkMode)}
                          >
                            {darkMode ? 'Claro' : 'Escuro'}
                          </Button>
                        </div>
                      </CardContent>
                    </Card>

                    <Card>
                      <CardHeader>
                        <CardTitle>Segurança e Privacidade</CardTitle>
                      </CardHeader>
                      <CardContent className="space-y-4">
                        <Button variant="outline" className="w-full">
                          Alterar Senha
                        </Button>
                      </CardContent>
                    </Card>
                  </div>
                </div>
              </TabsContent>
            </Tabs>
          </main>
        </div>
      </div>
    </div>
  )
}

export default App

