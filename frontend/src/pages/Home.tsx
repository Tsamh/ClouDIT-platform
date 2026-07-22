import { useView } from '@/context/ViewContext'
import { useTheme } from '@/context/ThemeContext'
import { DARK, LIGHT } from '@/components/palette'
import { IcUpload, IcCode } from '@/components/icons'

// Page d'accueil (clic sur le logo) : deux volets — charger des fichiers
// (Nouveau calcul) ou coder directement (Code).
export function Home() {
  const { setSection } = useView()
  const { theme } = useTheme()
  const c = theme === 'dark' ? DARK : LIGHT

  return (
    <div className="cd-page">
      <div className="cd-anim-up" style={{ textAlign: 'center', margin: '24px 0 30px' }}>
        <h1 style={{ color: c.textPrimary, fontSize: 26, fontWeight: 800, margin: '0 0 8px' }}>
          Bienvenue sur ClouDIT
        </h1>
        <p style={{ color: c.textMuted, fontSize: 14, margin: 0 }}>
          La plateforme de calcul GPU du Dakar Institute of Technology. Que voulez-vous faire ?
        </p>
      </div>

      <div className="cd-home">
        <div
          className="cd-home-card cd-anim-left"
          style={{ background: 'linear-gradient(135deg, #2e2e2e 0%, #014753 100%)' }}
          onClick={() => setSection('new')}
        >
          <div className="cd-home-icon"><IcUpload size={40} /></div>
          <h2>SALUT, Charger des fichiers</h2>
          <p>
            Téléversez votre script Python ou notebook avec vos donnees, et lancez
            le calcul sur le GPU en quelques clics.
          </p>
          <span className="cd-home-go">Nouveau calcul &rarr;</span>
        </div>

        <div
          className="cd-home-card cd-anim-right"
          style={{ background: 'linear-gradient(135deg, #014753 0%, #12809a 100%)' }}
          onClick={() => setSection('code')}
        >
          <div className="cd-home-icon"><IcCode size={40} /></div>
          <h2>Coder</h2>
          <p>
            Écrivez et éditez votre code directement dans le navigateur, puis
            exécutez-le sur le GPU avec un suivi en temps réel.
          </p>
          <span className="cd-home-go">Ouvrir l'editeur &rarr;</span>
        </div>
      </div>
    </div>
  )
}
