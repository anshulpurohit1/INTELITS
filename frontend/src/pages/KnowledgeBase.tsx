import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { knowledgeBaseAPI } from '../services/api'
import { Search, FileText, Tag, Clock, ThumbsUp, Eye, Plus, Edit, Trash2 } from 'lucide-react'
import { useAuthStore } from '../store/authStore'
import type { KnowledgeBase } from '../types'

export default function KnowledgeBase() {
  const { user } = useAuthStore()
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedCategory, setSelectedCategory] = useState<string>('all')
  const [selectedArticle, setSelectedArticle] = useState<KnowledgeBase | null>(null)
  const queryClient = useQueryClient()

  const isStaff = ['ADMIN', 'MANAGER', 'AGENT'].includes(user?.role || '')

  // Fetch all articles
  const { data: articlesResponse, isLoading } = useQuery({
    queryKey: ['kb-articles', searchQuery, selectedCategory],
    queryFn: async () => {
      const params: any = {}
      if (searchQuery) params.search = searchQuery
      if (selectedCategory && selectedCategory !== 'all') params.category = selectedCategory
      const response = await knowledgeBaseAPI.list(params)
      return response.data
    },
  })

  const articles = articlesResponse?.results || []

  // Mark article as helpful
  const helpfulMutation = useMutation({
    mutationFn: (articleId: number) => knowledgeBaseAPI.markHelpful(articleId, true),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['kb-articles'] })
    },
  })

  const categories = [
    { value: 'all', label: 'All Categories' },
    { value: 'HARDWARE', label: 'Hardware' },
    { value: 'SOFTWARE', label: 'Software' },
    { value: 'NETWORK', label: 'Network' },
    { value: 'ACCOUNT', label: 'Account & Access' },
    { value: 'OTHER', label: 'Other' },
  ]

  const handleArticleClick = async (article: KnowledgeBase) => {
    setSelectedArticle(article)
    // Increment view count
    try {
      await knowledgeBaseAPI.incrementViews(article.id)
      queryClient.invalidateQueries({ queryKey: ['kb-articles'] })
    } catch (error) {
      console.error('Failed to increment views:', error)
    }
  }

  return (
    <div className="h-full bg-gray-50">
      <div className="max-w-7xl mx-auto p-6">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Knowledge Base</h1>
              <p className="text-gray-600 mt-1">Find solutions and helpful articles</p>
            </div>
            {isStaff && (
              <button
                className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors"
                onClick={() => {/* TODO: Open create article modal */}}
              >
                <Plus className="w-4 h-4" />
                New Article
              </button>
            )}
          </div>

          {/* Search Bar */}
          <div className="relative">
            <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search articles..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-12 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Sidebar - Categories */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow p-4 sticky top-6">
              <h3 className="font-semibold text-gray-900 mb-3">Categories</h3>
              <div className="space-y-1">
                {categories.map((cat) => (
                  <button
                    key={cat.value}
                    onClick={() => setSelectedCategory(cat.value)}
                    className={`w-full text-left px-3 py-2 rounded-lg transition-colors ${
                      selectedCategory === cat.value
                        ? 'bg-indigo-50 text-indigo-700 font-medium'
                        : 'text-gray-700 hover:bg-gray-50'
                    }`}
                  >
                    {cat.label}
                  </button>
                ))}
              </div>

              {/* Stats */}
              <div className="mt-6 pt-6 border-t border-gray-200">
                <div className="text-sm text-gray-600">
                  <div className="flex justify-between mb-2">
                    <span>Total Articles</span>
                    <span className="font-semibold text-gray-900">{articles.length}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-3">
            {isLoading ? (
              <div className="text-center py-12">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
                <p className="text-gray-600 mt-4">Loading articles...</p>
              </div>
            ) : selectedArticle ? (
              /* Article Detail View */
              <div className="bg-white rounded-lg shadow">
                <div className="p-6 border-b border-gray-200">
                  <button
                    onClick={() => setSelectedArticle(null)}
                    className="text-indigo-600 hover:text-indigo-700 mb-4 flex items-center gap-2"
                  >
                    ← Back to articles
                  </button>
                  <h2 className="text-2xl font-bold text-gray-900 mb-2">{selectedArticle.title}</h2>
                  <div className="flex items-center gap-4 text-sm text-gray-600">
                    <span className="flex items-center gap-1">
                      <Tag className="w-4 h-4" />
                      {selectedArticle.category}
                    </span>
                    <span className="flex items-center gap-1">
                      <Eye className="w-4 h-4" />
                      {selectedArticle.view_count} views
                    </span>
                    <span className="flex items-center gap-1">
                      <ThumbsUp className="w-4 h-4" />
                      {selectedArticle.helpful_count} helpful
                    </span>
                    <span className="flex items-center gap-1">
                      <Clock className="w-4 h-4" />
                      {new Date(selectedArticle.updated_at).toLocaleDateString()}
                    </span>
                  </div>
                </div>
                
                <div className="p-6">
                  <div 
                    className="prose max-w-none"
                    dangerouslySetInnerHTML={{ __html: selectedArticle.content }}
                  />
                  
                  {selectedArticle.tags.length > 0 && (
                    <div className="mt-6 pt-6 border-t border-gray-200">
                      <div className="flex flex-wrap gap-2">
                        {selectedArticle.tags.map((tag) => (
                          <span
                            key={tag}
                            className="px-3 py-1 bg-gray-100 text-gray-700 rounded-full text-sm"
                          >
                            {tag}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  <div className="mt-6 pt-6 border-t border-gray-200">
                    <p className="text-gray-600 mb-3">Was this article helpful?</p>
                    <button
                      onClick={() => helpfulMutation.mutate(selectedArticle.id)}
                      disabled={helpfulMutation.isPending}
                      className="flex items-center gap-2 px-4 py-2 bg-green-50 text-green-700 rounded-lg hover:bg-green-100 transition-colors disabled:opacity-50"
                    >
                      <ThumbsUp className="w-4 h-4" />
                      {helpfulMutation.isPending ? 'Submitting...' : 'Yes, this helped'}
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              /* Articles List */
              <div className="space-y-4">
                {articles.length === 0 ? (
                  <div className="bg-white rounded-lg shadow p-12 text-center">
                    <FileText className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">No articles found</h3>
                    <p className="text-gray-600">
                      {searchQuery
                        ? 'Try adjusting your search terms'
                        : 'No articles available in this category'}
                    </p>
                  </div>
                ) : (
                  articles.map((article: KnowledgeBase) => (
                    <div
                      key={article.id}
                      onClick={() => handleArticleClick(article)}
                      className="bg-white rounded-lg shadow hover:shadow-md transition-shadow cursor-pointer p-6"
                    >
                      <div className="flex items-start justify-between mb-2">
                        <h3 className="text-lg font-semibold text-gray-900 hover:text-indigo-600 flex-1">
                          {article.title}
                        </h3>
                        {isStaff && (
                          <div className="flex gap-2 ml-4">
                            <button className="text-gray-400 hover:text-indigo-600">
                              <Edit className="w-4 h-4" />
                            </button>
                            <button className="text-gray-400 hover:text-red-600">
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </div>
                        )}
                      </div>
                      
                      <p className="text-gray-600 mb-4 line-clamp-2">
                        {article.content.replace(/<[^>]*>/g, '').substring(0, 200)}...
                      </p>
                      
                      <div className="flex items-center gap-4 text-sm text-gray-500">
                        <span className="flex items-center gap-1">
                          <Tag className="w-4 h-4" />
                          {article.category}
                        </span>
                        <span className="flex items-center gap-1">
                          <Eye className="w-4 h-4" />
                          {article.view_count}
                        </span>
                        <span className="flex items-center gap-1">
                          <ThumbsUp className="w-4 h-4" />
                          {article.helpful_count}
                        </span>
                        <span className="ml-auto text-gray-400">
                          {new Date(article.updated_at).toLocaleDateString()}
                        </span>
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
