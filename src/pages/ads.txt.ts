import type { APIRoute } from 'astro';
import { ADSENSE_CLIENT_ID } from '../lib/site';

export const GET: APIRoute = () => {
  const pubId = ADSENSE_CLIENT_ID.replace(/^ca-/, '').trim();
  const body = pubId
    ? `google.com, ${pubId}, DIRECT, f08c47fec0942fa0\n`
    : '# Google AdSense 승인 후 GitHub Variables에 PUBLIC_ADSENSE_CLIENT(ca-pub-...)를 설정하면 자동 채워집니다.\n';

  return new Response(body, {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
};
