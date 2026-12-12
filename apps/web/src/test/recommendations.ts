import type { Recommendation, RecommendationList } from '@/features/matching/recommendation'

const recommendation: Recommendation = {
  profile: {
    id: '11111111-1111-4111-8111-111111111111',
    display_name: 'Linh',
    full_name: 'Nguyen Thuy Linh',
    student_type: 'VIETNAMESE',
    bio: 'I enjoy photography, languages and meeting new students.',
    major: 'Computer Science',
    study_year: 3,
    nationality: 'Vietnamese',
    home_university: 'Vietnamese-German University',
    avatar: {
      id: 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',
      width: 800,
      height: 800,
    },
    interests: [
      {
        id: '22222222-2222-4222-8222-222222222222',
        code: 'photography',
        label: 'Photography',
        is_custom: false,
      },
      { id: null, code: null, label: 'Formula 1', is_custom: true },
    ],
    languages: [
      { code: 'en', label: 'English', proficiency: 'fluent', is_custom: false },
      { code: null, label: 'Thai', proficiency: 'beginner', is_custom: true },
    ],
    activities: [
      {
        id: '33333333-3333-4333-8333-333333333333',
        code: 'coffee-chat',
        label: 'Coffee chat',
        is_custom: false,
      },
    ],
  },
  score: 83,
  explanation: {
    interests: { similarity: 0.75, weight: 40, points: 30 },
    activities: { similarity: 0.8, weight: 35, points: 28 },
    languages: { similarity: 1, weight: 5, points: 5 },
    major: { similarity: 1, weight: 20, points: 20 },
  },
}

const recommendationList: RecommendationList = {
  items: [recommendation],
  page: 1,
  page_size: 20,
  total: 1,
  total_pages: 1,
}

export { recommendation, recommendationList }
