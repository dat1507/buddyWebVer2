import { Languages } from 'lucide-react'
import { useTranslation } from 'react-i18next'

import { Typography } from '@/components/ui/typography'
import type {
  CompatibilityExplanation,
  CompatibilitySignal,
  MatchingLanguage,
  MatchingPreference,
} from '@/features/matching/recommendation'
import type { CatalogLocale } from '@/features/profile/profile-catalog'

const compatibilitySignals = [
  'interests',
  'activities',
  'major',
  'languages',
] as const satisfies readonly (keyof CompatibilityExplanation)[]

function formatNumber(value: number, locale: CatalogLocale): string {
  return new Intl.NumberFormat(locale, { maximumFractionDigits: 2 }).format(value)
}

function PreferenceList({
  label,
  values,
}: {
  label: string
  values: readonly MatchingPreference[]
}) {
  const { t } = useTranslation()

  return (
    <div className="space-y-2">
      <Typography variant="small" className="font-semibold">
        {label}
      </Typography>
      {values.length > 0 ? (
        <ul aria-label={label} className="flex flex-wrap gap-2">
          {values.map((value) => (
            <li
              key={value.id ?? `custom:${value.label}`}
              className="max-w-full break-words rounded-full border border-border bg-background px-3 py-1 text-xs font-medium"
            >
              {value.label}
              {value.is_custom ? (
                <span className="sr-only"> {t('recommendedBuddies.customPreference')}</span>
              ) : null}
            </li>
          ))}
        </ul>
      ) : (
        <Typography variant="muted">{t('recommendedBuddies.noneShared')}</Typography>
      )}
    </div>
  )
}

function LanguageList({ values }: { values: readonly MatchingLanguage[] }) {
  const { t } = useTranslation()
  const label = t('recommendedBuddies.languages')

  return (
    <div className="space-y-2">
      <Typography variant="small" className="flex items-center gap-2 font-semibold">
        <Languages aria-hidden="true" className="size-4" />
        {label}
      </Typography>
      {values.length > 0 ? (
        <ul aria-label={label} className="flex flex-wrap gap-2">
          {values.map((value) => (
            <li
              key={value.code ?? `custom:${value.label}`}
              className="max-w-full break-words rounded-full border border-border bg-background px-3 py-1 text-xs font-medium"
            >
              {t('recommendedBuddies.languageValue', {
                language: value.label,
                proficiency: t(`recommendedBuddies.proficiencies.${value.proficiency}`),
              })}
              {value.is_custom ? (
                <span className="sr-only"> {t('recommendedBuddies.customPreference')}</span>
              ) : null}
            </li>
          ))}
        </ul>
      ) : (
        <Typography variant="muted">{t('recommendedBuddies.noneShared')}</Typography>
      )}
    </div>
  )
}

function CompatibilityRow({
  name,
  signal,
  locale,
}: {
  name: keyof CompatibilityExplanation
  signal: CompatibilitySignal
  locale: CatalogLocale
}) {
  const { t } = useTranslation()
  const label = t(`recommendedBuddies.signals.${name}`)

  return (
    <li className="space-y-1.5">
      <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-1 text-sm">
        <span>{label}</span>
        <span className="min-w-0 break-words font-semibold">
          {t('recommendedBuddies.signalDetails', {
            similarity: formatNumber(signal.similarity * 100, locale),
            points: formatNumber(signal.points, locale),
            weight: signal.weight,
          })}
        </span>
      </div>
      <progress
        aria-label={t('recommendedBuddies.signalProgress', { signal: label })}
        className="h-2 w-full accent-vgu-orange"
        max={signal.weight || 1}
        value={signal.points}
      />
    </li>
  )
}

function MatchingProfileDetails({
  profile,
}: {
  profile: {
    interests: readonly MatchingPreference[]
    activities: readonly MatchingPreference[]
    languages: readonly MatchingLanguage[]
  }
}) {
  const { t } = useTranslation()
  return (
    <section className="space-y-5" aria-label={t('recommendedBuddies.profileInformation')}>
      <PreferenceList label={t('recommendedBuddies.interests')} values={profile.interests} />
      <PreferenceList label={t('recommendedBuddies.activities')} values={profile.activities} />
      <LanguageList values={profile.languages} />
    </section>
  )
}

function CompatibilityDetails({
  explanation,
  locale,
  headingId,
}: {
  explanation: CompatibilityExplanation
  locale: CatalogLocale
  headingId: string
}) {
  const { t } = useTranslation()
  return (
    <section
      className="rounded-2xl border border-border/70 bg-muted/35 p-4"
      aria-labelledby={headingId}
    >
      <Typography as="h3" variant="h4" id={headingId}>
        {t('recommendedBuddies.compatibilityBreakdown')}
      </Typography>
      <Typography variant="muted" className="mt-1">
        {t('recommendedBuddies.compatibilityDescription')}
      </Typography>
      <ul className="mt-4 space-y-3">
        {compatibilitySignals.map((signal) => (
          <CompatibilityRow
            key={signal}
            name={signal}
            signal={explanation[signal]}
            locale={locale}
          />
        ))}
      </ul>
    </section>
  )
}

export { CompatibilityDetails, MatchingProfileDetails }
