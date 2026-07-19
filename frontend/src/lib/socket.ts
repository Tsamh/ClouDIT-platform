import { io, Socket } from 'socket.io-client'

// Connexion Socket.IO authentifiee par le jeton JWT. Le serveur range le client
// dans une room propre a son utilisateur : il ne recoit que les evenements de SES jobs.
export function createSocket(token: string): Socket {
  return io('/', {
    path: '/socket.io',
    transports: ['websocket', 'polling'],
    auth: { token },
    reconnection: true,
  })
}
