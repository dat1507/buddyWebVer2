import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { matchingClient } from '@/features/matching/matching-client'
import { profileClient } from '@/features/profile/profile-client'
import i18n from '@/i18n'
import { ApiError } from '@/lib/api'
import { MatchingPage } from '@/pages/user/matching-page'
import { completeProfileCompletion } from '@/test/profile-completion'
import { incomingInvitationList, sentInvitationList } from '@/test/invitations'
import { recommendationList } from '@/test/recommendations'

describe('REC-004 Recommended Buddies page', () => {
  let client: QueryClient

  beforeEach(async () => {
    await i18n.changeLanguage('en')
    client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    client.setQueryData(['profile', 'completion'], completeProfileCompletion)
    vi.spyOn(profileClient, 'readPhotoUrl').mockResolvedValue({
      id: recommendationList.items[0].profile.avatar.id,
      url: 'https://media.example.test/recommendation-avatar',
      expires_in: 300,
      expiresAt: Date.now() + 300_000,
    })
    vi.spyOn(matchingClient, 'readIncomingInvitations').mockResolvedValue({
      ...incomingInvitationList,
      items: [],
      total: 0,
      total_pages: 0,
    })
    vi.spyOn(matchingClient, 'readSentInvitations').mockResolvedValue({
      ...sentInvitationList,
      items: [],
      total: 0,
      total_pages: 0,
    })
    vi.spyOn(matchingClient, 'readCurrentBuddies')
  })

  afterEach(() => {
    cleanup()
    client.clear()
    vi.restoreAllMocks()
  })

  const renderPage = () =>
    render(
      <QueryClientProvider client={client}>
        <MemoryRouter>
          <MatchingPage />
        </MemoryRouter>
      </QueryClientProvider>,
    )

  it('renders only the requested card summary and opens the complete profile dialog', async () => {
    const read = vi
      .spyOn(matchingClient, 'readRecommendations')
      .mockResolvedValue(recommendationList)
    renderPage()

    expect(screen.getByText('Loading your recommendations…')).toBeVisible()
    const card = await screen.findByRole('article', { name: 'Linh' })
    expect(within(card).getByText('Vietnamese student')).toBeVisible()
    expect(within(card).getByText('Computer Science')).toBeVisible()
    expect(within(card).getByText('83%')).toBeVisible()
    expect(within(card).queryByRole('img')).not.toBeInTheDocument()
    expect(within(card).queryByText('Photography')).not.toBeInTheDocument()
    expect(within(card).queryByText('Formula 1')).not.toBeInTheDocument()
    expect(within(card).queryByText('English · Fluent')).not.toBeInTheDocument()
    expect(within(card).queryByText('Monday, 09:00–11:00')).not.toBeInTheDocument()
    expect(within(card).queryByRole('progressbar')).not.toBeInTheDocument()
    expect(screen.queryByText('Availability comparison week: Sep 21, 2026')).not.toBeInTheDocument()
    expect(within(card).getByRole('button', { name: 'View profile' })).toBeEnabled()
    expect(within(card).getByRole('button', { name: 'Send invitation' })).toBeEnabled()
    expect(profileClient.readPhotoUrl).not.toHaveBeenCalled()

    fireEvent.click(within(card).getByRole('button', { name: 'View profile' }))
    const dialog = screen.getByRole('dialog', { name: 'Profile details for Linh' })
    expect(
      await within(dialog).findByRole('img', { name: 'Profile photo for Linh' }),
    ).toHaveAttribute('src', 'https://media.example.test/recommendation-avatar')
    expect(within(dialog).getByText('Nguyen Thuy Linh')).toBeVisible()
    expect(
      within(dialog).getByText('I enjoy photography, languages and meeting new students.'),
    ).toBeVisible()
    expect(within(dialog).getByText('Photography')).toBeVisible()
    expect(within(dialog).getByText('Coffee chat')).toBeVisible()
    expect(within(dialog).getByText('English · Fluent')).toBeVisible()
    expect(within(dialog).queryByText('Monday, 09:00–11:00')).not.toBeInTheDocument()
    expect(within(dialog).getByText('75% match · 30 / 40 points')).toBeVisible()
    expect(within(dialog).getByText('100% match · 20 / 20 points')).toBeVisible()
    expect(within(dialog).getByText('Year 3')).toBeVisible()
    expect(within(dialog).getByText('Vietnamese')).toBeVisible()
    expect(within(dialog).getByText('Vietnamese-German University')).toBeVisible()
    expect(within(dialog).getAllByRole('progressbar')).toHaveLength(4)
    fireEvent.click(within(dialog).getByRole('button', { name: 'Close profile' }))
    const resultHeading = screen.getByRole('heading', { name: 'Recommendation results' })
    const invitationsHeading = screen.getByRole('heading', { name: 'Invitations' })
    const incomingHeading = screen.getByRole('heading', { name: 'Incoming invitations' })
    const sentHeading = screen.getByRole('heading', { name: 'Sent invitations' })
    expect(
      resultHeading.compareDocumentPosition(invitationsHeading) & Node.DOCUMENT_POSITION_FOLLOWING,
    ).not.toBe(0)
    expect(
      invitationsHeading.compareDocumentPosition(incomingHeading) &
        Node.DOCUMENT_POSITION_FOLLOWING,
    ).not.toBe(0)
    expect(
      incomingHeading.compareDocumentPosition(sentHeading) & Node.DOCUMENT_POSITION_FOLLOWING,
    ).not.toBe(0)
    expect(screen.getByRole('heading', { name: 'Incoming invitations' })).toBeVisible()
    expect(screen.getByRole('heading', { name: 'Sent invitations' })).toBeVisible()
    expect(screen.queryByRole('heading', { name: 'Current Buddies' })).not.toBeInTheDocument()
    expect(matchingClient.readCurrentBuddies).not.toHaveBeenCalled()
    expect(read).toHaveBeenCalledWith({
      locale: 'en',
      page: 1,
      pageSize: 20,
      signal: expect.any(AbortSignal),
    })
  })

  it('does not preload recommendation or avatar data while matching is locked', () => {
    client.setQueryData(['profile', 'completion'], {
      ...completeProfileCompletion,
      matching_eligible: false,
      reasons: ['EMAIL_VERIFICATION_REQUIRED'],
    })
    const read = vi.spyOn(matchingClient, 'readRecommendations')
    renderPage()

    expect(screen.getByRole('heading', { name: 'Recommendations are locked' })).toBeVisible()
    const verificationLinks = screen.getAllByRole('link', {
      name: 'Manage email verification',
    })
    expect(verificationLinks).toHaveLength(1)
    verificationLinks.forEach((link) => expect(link).toHaveAttribute('href', '/user/settings'))
    expect(read).not.toHaveBeenCalled()
    expect(matchingClient.readIncomingInvitations).not.toHaveBeenCalled()
    expect(matchingClient.readSentInvitations).not.toHaveBeenCalled()
    expect(matchingClient.readCurrentBuddies).not.toHaveBeenCalled()
    expect(profileClient.readPhotoUrl).not.toHaveBeenCalled()
  })

  it('keeps long custom labels contained and falls back safely when an avatar cannot load', async () => {
    const longLabel =
      'A custom interest label that remains readable without overflowing the recommendation card'
    vi.mocked(profileClient.readPhotoUrl).mockRejectedValueOnce(new ApiError(503, 'server'))
    vi.spyOn(matchingClient, 'readRecommendations').mockResolvedValue({
      ...recommendationList,
      items: [
        {
          ...recommendationList.items[0],
          profile: {
            ...recommendationList.items[0].profile,
            interests: [
              ...recommendationList.items[0].profile.interests,
              { id: null, code: null, label: longLabel, is_custom: true },
            ],
          },
        },
      ],
    })
    renderPage()

    const card = await screen.findByRole('article', { name: 'Linh' })
    fireEvent.click(within(card).getByRole('button', { name: 'View profile' }))
    expect(
      await screen.findByRole('img', { name: 'Profile photo unavailable for Linh' }),
    ).toBeVisible()
    expect(screen.getByText(longLabel).closest('li')).toHaveClass('max-w-full', 'break-words')
  })

  it('renders multiple candidates in exactly the order returned by the server', async () => {
    const second = {
      ...recommendationList.items[0],
      score: 99,
      profile: {
        ...recommendationList.items[0].profile,
        id: '66666666-6666-4666-8666-666666666666',
        display_name: 'Alex',
        full_name: 'Alex Example',
      },
    }
    vi.spyOn(matchingClient, 'readRecommendations').mockResolvedValue({
      ...recommendationList,
      items: [recommendationList.items[0], second],
      total: 2,
    })
    renderPage()

    const cards = await screen.findAllByRole('article')
    expect(cards.map((card) => card.getAttribute('aria-labelledby'))).toHaveLength(2)
    expect(within(cards[0]).getByRole('heading', { name: 'Linh' })).toBeVisible()
    expect(within(cards[1]).getByRole('heading', { name: 'Alex' })).toBeVisible()
    expect(screen.queryByText(/private@example\.com/i)).not.toBeInTheDocument()
    expect(screen.queryByText(recommendationList.items[0].profile.id)).not.toBeInTheDocument()

    fireEvent.click(within(cards[1]).getByRole('button', { name: 'View profile' }))
    const dialog = screen.getByRole('dialog', { name: 'Profile details for Alex' })
    expect(within(dialog).getByText('Alex Example')).toBeVisible()
    expect(within(dialog).queryByText('Nguyen Thuy Linh')).not.toBeInTheDocument()
  })

  it('closes the profile dialog with Escape or the backdrop and restores focus and scrolling', async () => {
    vi.spyOn(matchingClient, 'readRecommendations').mockResolvedValue(recommendationList)
    renderPage()

    const trigger = await screen.findByRole('button', { name: 'View profile' })
    trigger.focus()
    fireEvent.click(trigger)
    expect(screen.getByRole('button', { name: 'Close profile' })).toHaveFocus()
    expect(document.body.style.overflow).toBe('hidden')

    fireEvent.keyDown(document, { key: 'Escape' })
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    expect(trigger).toHaveFocus()
    expect(document.body.style.overflow).toBe('')

    fireEvent.click(trigger)
    fireEvent.click(screen.getByTestId('recommendation-profile-backdrop'))
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    expect(trigger).toHaveFocus()
  })

  it('uses consistent fallbacks for missing optional profile details', async () => {
    vi.spyOn(matchingClient, 'readRecommendations').mockResolvedValue({
      ...recommendationList,
      items: [
        {
          ...recommendationList.items[0],
          profile: {
            ...recommendationList.items[0].profile,
            full_name: null,
            bio: null,
            major: null,
            study_year: null,
            nationality: null,
            home_university: null,
            activities: [],
          },
        },
      ],
    })
    renderPage()

    fireEvent.click(await screen.findByRole('button', { name: 'View profile' }))
    const dialog = screen.getByRole('dialog', { name: 'Profile details for Linh' })
    expect(within(dialog).getAllByText('Not provided').length).toBeGreaterThanOrEqual(6)
    expect(within(dialog).getByText('None shared')).toBeVisible()
    expect(within(dialog).queryByText('No weekly availability shared.')).not.toBeInTheDocument()
  })

  it('renders empty and sanitized retryable error states', async () => {
    const read = vi
      .spyOn(matchingClient, 'readRecommendations')
      .mockResolvedValueOnce({ ...recommendationList, items: [], total: 0, total_pages: 0 })
    const first = renderPage()
    expect(await screen.findByRole('heading', { name: 'No recommendations yet' })).toBeVisible()
    first.unmount()
    client.clear()
    client.setQueryData(['profile', 'completion'], completeProfileCompletion)

    read
      .mockRejectedValueOnce(new ApiError(503, 'server'))
      .mockResolvedValueOnce(recommendationList)
    renderPage()
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'We could not load your current recommendations.',
    )
    expect(screen.queryByText('API request failed')).not.toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Try again' }))
    expect(await screen.findByRole('article', { name: 'Linh' })).toBeVisible()
  })

  it('requests the next server page and keeps the server-provided order', async () => {
    const firstPage = {
      ...recommendationList,
      total: 21,
      total_pages: 2,
    }
    const secondPage = {
      ...recommendationList,
      page: 2,
      total: 21,
      total_pages: 2,
      items: [
        {
          ...recommendationList.items[0],
          profile: {
            ...recommendationList.items[0].profile,
            id: '55555555-5555-4555-8555-555555555555',
            display_name: 'Minh',
          },
        },
      ],
    }
    const read = vi
      .spyOn(matchingClient, 'readRecommendations')
      .mockResolvedValueOnce(firstPage)
      .mockResolvedValueOnce(secondPage)
    renderPage()
    await screen.findByRole('article', { name: 'Linh' })

    fireEvent.click(screen.getByRole('button', { name: 'Next' }))
    expect(await screen.findByRole('article', { name: 'Minh' })).toBeVisible()
    await waitFor(() => expect(read).toHaveBeenCalledTimes(2))
    expect(read.mock.calls[1][0]).toEqual({
      locale: 'en',
      page: 2,
      pageSize: 20,
      signal: expect.any(AbortSignal),
    })
    expect(screen.getByText('Page 2 of 2')).toBeVisible()
    expect(screen.getByRole('button', { name: 'Next' })).toBeDisabled()
  })

  it('switches labels and re-queries localized recommendations in German', async () => {
    const read = vi
      .spyOn(matchingClient, 'readRecommendations')
      .mockResolvedValue(recommendationList)
    renderPage()
    await screen.findByRole('article', { name: 'Linh' })

    await i18n.changeLanguage('de')
    expect(
      await screen.findByRole('heading', { level: 1, name: 'Empfohlene Buddys' }),
    ).toBeVisible()
    await waitFor(() =>
      expect(read).toHaveBeenCalledWith(
        expect.objectContaining({ locale: 'de', page: 1, pageSize: 20 }),
      ),
    )
  })
})
