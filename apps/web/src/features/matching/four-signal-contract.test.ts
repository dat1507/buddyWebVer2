import { describe, expect, it } from 'vitest'

import { parseCurrentBuddyList } from '@/features/matching/current-buddy'
import {
  incomingInvitationListSchema,
  sentInvitationListSchema,
  parseContract,
} from '@/features/matching/invitation'
import { parseRecommendationList } from '@/features/matching/recommendation'
import { parseOwnProfile } from '@/features/profile/profile'
import { ApiError } from '@/lib/api'
import { currentBuddyList } from '@/test/current-buddies'
import { incomingInvitationList, sentInvitationList } from '@/test/invitations'
import { completeOwnProfile } from '@/test/profile'
import { recommendationList } from '@/test/recommendations'

const contracts = [
  {
    name: 'recommendations',
    payload: recommendationList,
    parse: (value: unknown) => parseRecommendationList(value),
    participant: 'profile',
  },
  {
    name: 'incoming invitations',
    payload: incomingInvitationList,
    parse: (value: unknown) => parseContract(incomingInvitationListSchema, value),
    participant: 'sender',
  },
  {
    name: 'sent invitations',
    payload: sentInvitationList,
    parse: (value: unknown) => parseContract(sentInvitationListSchema, value),
    participant: 'recipient',
  },
  {
    name: 'current buddies',
    payload: currentBuddyList,
    parse: (value: unknown) => parseCurrentBuddyList(value),
    participant: 'buddy',
  },
]

describe.each(contracts)('four-signal $name transport', ({ payload, parse, participant }) => {
  it('accepts exact four-signal weights and missing optional profile data', () => {
    const value = structuredClone(payload)
    expect(parse(value)).toEqual(value)
    const item = value.items[0] as unknown as Record<string, unknown>
    const explanation = item.explanation as Record<string, { weight: number }>
    expect(
      Object.fromEntries(Object.entries(explanation).map(([key, signal]) => [key, signal.weight])),
    ).toEqual({ interests: 40, activities: 35, major: 20, languages: 5 })
    const profile = item[participant] as Record<string, unknown>
    profile.major = null
    profile.activities = []
    expect(() => parse(value)).not.toThrow()
  })

  it.each([
    'legacy signal',
    'legacy weight',
    'missing signal',
    'participant schedule',
    'comparison week',
  ])('rejects %s without weakening strict contracts', (variant) => {
    const value = structuredClone(payload)
    const item = value.items[0] as unknown as Record<string, unknown>
    const explanation = item.explanation as Record<string, unknown>
    if (variant === 'legacy signal')
      explanation.availability = { similarity: 1, weight: 15, points: 15 }
    if (variant === 'legacy weight') explanation.major = { similarity: 1, weight: 5, points: 5 }
    if (variant === 'missing signal') delete explanation.major
    if (variant === 'participant schedule')
      (item[participant] as Record<string, unknown>).availability = null
    if (variant === 'comparison week') {
      const target = participant === 'buddy' ? item : (value as unknown as Record<string, unknown>)
      target.reference_week_start = '2026-09-21'
    }
    expect(() => parse(value)).toThrow(ApiError)
  })
})

it('ignores obsolete own-profile data without retaining or validating a schedule', () => {
  const parsed = parseOwnProfile({ ...completeOwnProfile, availability: { malformed: true } })
  expect(parsed).toEqual(completeOwnProfile)
  expect(parsed).not.toHaveProperty('availability')
})
