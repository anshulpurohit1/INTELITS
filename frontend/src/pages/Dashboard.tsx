import { useAuthStore } from '../store/authStore'

export default function Dashboard() {
  const { user } = useAuthStore()

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-2xl font-bold mb-4">Welcome, {user?.full_name}!</h2>
        <p className="text-gray-600">
          Role: <span className="font-semibold">{user?.role}</span>
        </p>
        <p className="text-gray-600">
          Location: <span className="font-semibold">{user?.location}</span>
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-2">Open Tickets</h3>
          <p className="text-3xl font-bold text-blue-600">--</p>
        </div>
        
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-2">Pending Response</h3>
          <p className="text-3xl font-bold text-yellow-600">--</p>
        </div>
        
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-2">Resolved Today</h3>
          <p className="text-3xl font-bold text-green-600">--</p>
        </div>
      </div>

      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold mb-2">🚀 System Status</h3>
        <p className="text-gray-700">
          Frontend and backend services are running. The full UI is under development.
        </p>
        <p className="text-sm text-gray-600 mt-2">
          ✅ Google Gemini AI Integration Active
        </p>
      </div>
    </div>
  )
}
