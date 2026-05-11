import { motion } from 'framer-motion'
import { Trophy, Music2, Gamepad2 } from 'lucide-react'
import { Avatar } from '@/components/ui/Avatar'
import { Card, CardContent } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { useAuth } from '@/hooks/useAuth'

export default function ProfilePage() {
  const { user } = useAuth()
  if (!user) return null

  const winRate = user.total_games > 0
    ? Math.round((user.total_wins / user.total_games) * 100)
    : 0

  const stats = [
    { icon: Gamepad2, label: 'Games Played', value: user.total_games },
    { icon: Trophy, label: 'Wins', value: user.total_wins },
    { icon: Music2, label: 'Win Rate', value: `${winRate}%` },
  ]

  return (
    <div className="max-w-2xl mx-auto px-6 py-8">
      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
        {/* Profile header */}
        <Card className="mb-6">
          <CardContent className="flex items-center gap-6 py-6">
            <Avatar src={user.avatar_url} name={user.display_name} size="xl" />
            <div>
              <h1 className="text-2xl font-display font-bold text-white">{user.display_name}</h1>
              {user.email && <p className="text-sm text-white/50 mt-1">{user.email}</p>}
              <div className="flex items-center gap-2 mt-2">
                <Badge variant="success">Spotify Connected</Badge>
                <Badge variant="default">Member since {new Date(user.created_at).getFullYear()}</Badge>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Stats */}
        <div className="grid grid-cols-3 gap-4">
          {stats.map(({ icon: Icon, label, value }) => (
            <Card key={label}>
              <CardContent className="flex flex-col items-center text-center py-6">
                <Icon className="w-6 h-6 text-brand-400 mb-2" />
                <p className="text-2xl font-bold text-white">{value}</p>
                <p className="text-xs text-white/40 mt-1">{label}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </motion.div>
    </div>
  )
}
