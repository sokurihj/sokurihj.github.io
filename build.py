#!/usr/bin/env python3
"""냥비트 사이트 전체를 한 틀에서 만든다 — 첫 화면 · 앱 페이지(앱마다 같은 틀) · 소개, 세 언어.
  한국어 /, /moanyang/, /nyangnyang/, /about/   일본어 /ja/...   영어 /en/...
문구·앱을 고치면 아래 APPS·UI를 고치고 `python3 build.py`를 다시 돌린다(손으로 HTML을 고치면 언어끼리 어긋난다).
모양은 style.css, 움직임(목록에서 빼꼼하는 고양이·폰 스크롤 발자국)은 main.js.
처리방침·약관은 예전 저장소(moanyang-site · nyangnyang-site)에 그대로 있다 — 앱스토어에 등록된 주소라 옮기지 않는다."""
import hashlib, os, re
from html import escape

LANGS = ('ko', 'ja', 'en')
# App Store 링크는 나라 표시가 없으면 보는 사람의 나라로 가서 사이트 언어와 어긋난다 — 언어별로 스토어 나라를 못 박는다
STORE_CC = {'ko': 'kr', 'en': 'us', 'ja': 'jp'}
PREFIX = {'ko': '/', 'ja': '/ja/', 'en': '/en/'}
EMAIL = 'sokurihj@gmail.com'
SNS = [('Threads', 'https://www.threads.com/@nyangbit.app'), ('Instagram', 'https://www.instagram.com/nyangbit.app/')]  # 주소를 채우면 소개 페이지에 링크가 생긴다

def ver(f):  # 파일이 바뀌면 주소가 바뀌게 — 브라우저가 옛 스타일을 붙들고 있지 않도록
    return hashlib.md5(open(f, 'rb').read()).hexdigest()[:8]

UI = {
 'ko': dict(studio='냥비트', apps='앱', about='소개',
            home_h='고양이랑 같이,<br>작은 앱을 만듭니다', home_p='매일 조금씩 손이 가는 앱을 하나씩 만들고 있어요.',
            how='이런 앱이에요', platforms='지원 기기', get='받기', prev='이전 화면', next='다음 화면', soon='곧 출시', faq='자주 묻는 질문',
            others='다른 앱', privacy='개인정보 처리방침', terms='이용약관', contact='문의',
            about_h='냥비트는요', about_p=['혼자 앱을 만드는 작은 작업실이에요.', '책 읽기, 돈 모으기처럼 꾸준히 하기 어려운 일을 고양이와 함께라면 조금 더 오래 할 수 있다고 믿어요. 그래서 앱마다 고양이가 한 마리씩 살고 있어요.'],
            next_app=('다음 앱', '만드는 중'),
            about_kind='혼자 꾸리는 앱 작업실', about_say='메일은 내가 직접 읽는다냥', made='만든 앱', sns_h='SNS',
            about_big='꾸준히 하기 어려운 일을,<br>고양이랑 같이.',
            ways=[('혼자 다 해요', '기획, 그림, 개발, 문의 답장까지 한 사람이 해요. 메일을 보내면 만든 사람이 직접 읽고 답해요.'),
                  ('하루 잠깐이면 돼요', '오래 붙잡아 두는 앱보다, 하루에 한 번 잠깐 열고 닫는 앱을 만들어요.'),
                  ('고양이가 한 마리씩', '앱마다 고양이가 살아요. 혼자 하는 기록이 덜 심심하도록요.')]),
 'ja': dict(studio='ニャンビット', apps='アプリ', about='紹介',
            home_h='ねこと一緒に、<br>小さなアプリを<br>つくっています', home_p='毎日ちょっとずつ使いたくなるアプリを、ひとつずつつくっています。',
            how='こんなアプリです', platforms='対応端末', get='ダウンロード', prev='前の画面', next='次の画面', soon='近日公開', faq='よくある質問',
            others='ほかのアプリ', privacy='プライバシーポリシー', terms='利用規約', contact='お問い合わせ',
            about_h='ニャンビットについて', about_p=['ひとりでアプリをつくっている小さな工房です。', '読書や貯金のように続けにくいことも、ねこと一緒なら少し長く続けられると思っています。だから、どのアプリにもねこが一匹ずつ住んでいます。'],
            next_app=('次のアプリ', 'つくっています'),
            about_kind='ひとりで営むアプリ工房', about_say='メールはわたしが直接読むにゃ', made='つくったアプリ', sns_h='SNS',
            about_big='続けにくいことを、<br>ねこと一緒に。',
            ways=[('ぜんぶひとりで', '企画、イラスト、開発、お問い合わせへの返信まで、ひとりで担当しています。メールはつくった本人が読んでお返事します。'),
                  ('一日ちょっとだけ', '長く引きとめるアプリより、一日に一度さっと開いて閉じるアプリをつくっています。'),
                  ('ねこが一匹ずつ', 'どのアプリにもねこが住んでいます。ひとりで続ける記録が、少しでも楽しくなるように。')]),
 'en': dict(studio='NyangBit', apps='Apps', about='About',
            home_h='Small apps,<br>made with a cat', home_p='Little apps you’ll want to open a bit every day — made one at a time.',
            how='What it does', platforms='Platforms', get='Get the app', prev='Previous screenshot', next='Next screenshot', soon='Coming soon', faq='FAQ',
            others='Other apps', privacy='Privacy Policy', terms='Terms', contact='Contact',
            about_h='About NyangBit', about_p=['A tiny one-person app studio.', 'Habits like reading and saving are hard to keep up — but with a cat by your side, you might stick with them a little longer. So every app has a cat living in it.'],
            next_app=('Next app', 'In the works'),
            about_kind='A one-person app studio', about_say='I read every email myself, meow', made='Apps', sns_h='Social',
            about_big='Hard-to-keep habits,<br>kept with a cat.',
            ways=[('One person, all of it', 'Planning, drawing, coding and answering your emails — all done by one person. Your message is read by the person who made the app.'),
                  ('A minute a day', 'Not apps that hold on to you, but apps you open for a moment once a day and close again.'),
                  ('A cat in every app', 'Every app has a cat living in it, so keeping a record on your own feels a little less lonely.')]),
}

# 앱 — 첫 화면 목록·앱 페이지·아래 "다른 앱" 목록이 모두 여기서 나온다. 순서가 곧 번호.
APPS = [
 dict(slug='nyangnyang', en_name='Meow Shelf', icon='assets/nyangnyang.png', poster='#efe0c2',
      # 순서: 촬영(OCR)이 첫 장 — 이 앱의 가장 큰 매력을 첫 화면에서 보이려고. 번호는 스토어 스크린샷 번호(v3) 그대로이고, 대체 글(alts)도 이 순서를 따른다: 촬영·홈·책탑·서재·타이머·공유카드·도감·태그·인물관계도·위젯
      shots={l: [f'assets/shots/nyangnyang-{l}-{i}.webp' for i in range(1, 11)] for l in LANGS},
      og='assets/og/nyangnyang-{lang}.jpg?v=2',
      promise={
        'ko': [('로그인 없이 바로 써요', '책 등록부터 구절 기록, 고양이 모으기까지 가입 없이 다 돼요.'), ('기록은 내 폰에 저장돼요', '로그인하기 전에는 책과 구절이 서버에 올라가지 않아요.'), ('광고도 구독도 없어요', '기본 기능은 모두 무료예요. 일부 기능만 한 번 결제하면 계속 써요.')],
        'ja': [('ログインなしですぐ使えます', '本の登録から文章の記録、ねこ集めまで、会員登録は不要です。'), ('記録はこの端末に保存されます', 'ログインするまで、本や文章がサーバーに送られることはありません。'), ('広告もサブスクもありません', '基本の機能はすべて無料。一部の機能だけ、一度の購入でずっと使えます。')],
        'en': [('Use it without logging in', 'From adding books to saving quotes and collecting cats, no account needed.'), ('Your records stay on your phone', 'Nothing is uploaded to our server until you log in.'), ('No ads, no subscriptions', 'The core is free. A few extras unlock with a one-time purchase.')],
      },
      free={'ko': '무료로 시작 · 광고 없음 · 로그인 필요 없음', 'ja': '無料で始められます · 広告なし · ログイン不要', 'en': 'Free to start · No ads · No sign-in needed'},
      alts={'ko': ['찍으면 끝, 문장을 옮겨 적어요. 사진 속 글자를 자동으로 읽어줘요', '고양이들이 지키는 나만의 서재. 읽은 책과 문장을 모으는 곳', '다 읽은 책이 탑으로 쌓여요. 쪽수만큼 두꺼워지는 나만의 책 탑', '읽은 책과 문장이 차곡차곡 쌓여요. 읽는 중인 책도, 다 읽은 책도 한눈에', '다이얼을 돌려 독서 시간을 정해요. 시간을 정하고 고양이를 눌러 시작', '마음에 든 문장은 예쁜 카드로 공유. 배경과 글꼴을 골라 SNS에 바로', '책을 담을 때마다 새 냥냥이를 만나요. 하나씩 채워가는 냥냥이 도감', '태그로 이어 보는 나만의 생각 지도. 점을 누르면 이어진 문장이 보여요', '인물 관계도로 이야기를 한눈에. 인물을 끌어 옮기며 정리해요', '홈 화면에서도 냥냥이가 반겨줘요. 오늘의 문장 · 독서 현황 · 잠금화면 바로 기록'], 'ja': ['撮ったらおしまい、一節を書き写します。写真の中の文字を自動で読み取ります', '猫たちが守るわたしの本棚。読んだ本と一節をまとめて置ける場所', '読んだ本がタワーになる! ページ数で本の厚みが変わります', '読んだ本と一節がどんどん貯まります。読書中も読了もひと目で', 'ダイヤルを回して読書時間を決めます。時間を決めたらにゃんこをタップして開始', 'お気に入りの一節はカードでシェア。背景と書体を選んでSNSにすぐ投稿', '本を登録するたびににゃんこに会える! ひとつずつ集めるにゃんこ図鑑', 'タグでつなぐわたしの思考マップ。点をタップするとつながった一節が見られます', '人物相関図で物語をひと目で。人物をドラッグして整理できます', 'ホーム画面でもにゃんこがお出迎え！今日の一節 · 読書の記録 · ロック画面'], 'en': ['Snap it and the quote is saved! Reads the text in your photo for you', 'Cats guard your own library! Where your books and quotes live', 'Finished books stack into a tower! Thicker books make a taller tower', 'Your books and quotes pile up! Reading or finished, all at a glance', 'Turn the dial to set your reading time! Pick a time, then tap the cat to start', 'Turn a quote into a pretty card! Pick a background and font, then share', 'Meet a new cat with every book! Fill your cat collection one by one', 'A map of your thoughts, linked by tags! Tap a dot to see the connected quotes', 'See the whole story at a glance with a character map! Drag characters around to organize them', 'Cats wait on your Home Screen! Daily quote · Progress · Lock Screen']},
      store=[('App Store', 'https://apps.apple.com/{cc}/app/id6806888734'), ('Google Play', 'https://play.google.com/store/apps/details?id=com.nyangnyangseoga.app&amp;hl={hl}')],
      legal={'privacy': {'ko': '/nyangnyang-site/privacy.html', 'ja': '/nyangnyang-site/ja/privacy.html', 'en': '/nyangnyang-site/en/privacy.html'},
             'terms': {'ko': '/nyangnyang-site/terms.html', 'ja': '/nyangnyang-site/ja/terms.html', 'en': '/nyangnyang-site/en/terms.html'}},
      faq={"ko": "<h3>로그인해야 쓸 수 있나요?</h3>\n<p>아니요. 책 등록, 구절·메모 기록, 단어장, 독서 시간, 고양이 모으기는 로그인 없이 바로 쓸 수 있어요. 로그인은 서버 백업과 피드를 쓰고 싶을 때만 하면 돼요.</p>\n<h3>폰을 바꾸면 기록은 어떻게 옮기나요?</h3>\n<p>기록은 기본적으로 내 기기에만 저장돼서, 앱을 지우면 함께 사라져요. <b>설정 → 기록 보관하기</b>로 파일을 만들어 두면 새 기기에서 \"보관해 둔 파일 불러오기\"로 모두 되살릴 수 있어요. 로그인해 두면 책·구절·메모·단어장은 서버에도 백업돼요.</p>\n<h3>찍은 사진은 어디로 보내지나요?</h3>\n<p>아이폰에서는 사진 속 글자를 기기 안에서 읽어서 사진이 밖으로 나가지 않아요. 안드로이드에서는 글자를 더 정확하게 읽으려고 사진을 서버를 거쳐 Google Cloud Vision으로 보내요. 사진은 저장하지 않고 읽어 낸 글자만 돌려받으며, 인터넷에 연결되어 있지 않으면 기기 안에서 읽어요. 자세한 내용은 <a href=\"/nyangnyang-site/privacy.html\">개인정보 처리방침</a>에 있어요.</p>\n<h3>무료인가요?</h3>\n<p>책 기록, 구절 촬영, 단어장, 독서 시간, 고양이 모으기, 백업, 피드는 모두 무료이고 횟수 제한도 없어요. 공유 카드 추가 템플릿, 인물 관계도 3명 이상, 태그 그래프 3개 이상, 프리미엄 고양이(캣타워에 상주하는 특별한 고양이)만 유료이고, 한 번 사면 계속 쓸 수 있어요. 구독도 광고도 없어요.</p>\n<h3>폰을 바꾸면 산 기능은 어떻게 되나요?</h3>\n<p>같은 Apple 계정으로 로그인한 새 아이폰에서 <b>구매 복원</b>을 누르면 추가 결제 없이 다시 열려요. 안드로이드는 같은 Google 계정으로 로그인한 새 폰에서 똑같이 하면 돼요. 다만 아이폰과 안드로이드 사이에서는 구매 내역이 옮겨지지 않아요.</p>\n<h3>환불은 어떻게 하나요?</h3>\n<p>결제는 Apple이 처리해서 환불도 Apple에 요청해야 해요. <a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>에서 신청할 수 있어요. 안드로이드는 Google Play가 결제를 처리해서 환불도 Google Play에 요청해야 해요. <a href=\"https://play.google.com/store/account/orderhistory\">Google Play 주문 내역</a>에서 신청할 수 있어요. 결제했는데 기능이 열리지 않으면 메일로 알려 주세요.</p>", "ja": "<h3>ログインしないと使えませんか？</h3>\n<p>いいえ。本の登録、文章・メモの記録、読書時間、ねこ集めはログインなしですぐに使えます。ログインが必要なのは、サーバーへのバックアップとフィードを使うときだけです。</p>\n<h3>機種変更のとき、記録はどう移しますか？</h3>\n<p>記録は基本的にこの端末にのみ保存されるため、アプリを削除すると一緒に消えます。<b>設定 → 記録を保管する</b>でファイルを作っておけば、新しい端末の「保管したファイルを読み込む」からすべて戻せます。ログインしていれば、本・文章・メモはサーバーにもバックアップされます。</p>\n<h3>撮った写真はどこに送られますか？</h3>\n<p>iPhoneでは写真の文字を端末内で読み取るため、写真が外部に送られることはありません。Androidでは、文字をより正確に読み取るために写真をサーバー経由でGoogle Cloud Visionに送信します。写真は保存されず、認識された文字だけが戻ってきます。インターネットに接続できないときは端末内で読み取ります。詳しくは<a href=\"/nyangnyang-site/ja/privacy.html\">プライバシーポリシー</a>をご確認ください。</p>\n<h3>無料ですか？</h3>\n<p>本の記録、文章の撮影、読書時間、ねこ集め、バックアップ、フィードはすべて無料で、回数の制限もありません。共有カードの追加テンプレート、人物相関図の3人以上、タググラフの3つ以上、プレミアムにゃんこ（キャットタワーに居続ける特別なにゃんこ）のみ有料で、一度購入すればずっと使えます。サブスクリプションも広告もありません。</p>\n<h3>機種変更すると購入した機能はどうなりますか？</h3>\n<p>同じApple アカウントでサインインした新しいiPhoneで<b>購入の復元</b>すると、追加の支払いなしで再び使えます。Androidでは、同じGoogleアカウントでサインインした新しい端末で同様に操作してください。iPhoneとAndroidの間では購入は引き継がれません。</p>\n<h3>返金するには？</h3>\n<p>決済はAppleが行うため、返金もAppleにご請求ください。<a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>から申請できます。AndroidではGoogle Playが決済を行うため、返金もGoogle Playにご請求ください。<a href=\"https://play.google.com/store/account/orderhistory\">Google Playの注文履歴</a>から申請できます。購入したのに機能が使えない場合はメールでお知らせください。</p>", "en": "<h3>Do I need to log in?</h3>\n<p>No. Adding books, saving quotes and notes, reading time and collecting cats all work without logging in. You only need to log in for server backup and the feed.</p>\n<h3>How do I move my records to a new phone?</h3>\n<p>Your records are stored only on your device by default, so deleting the app deletes them too. Make a file with <b>Settings → Back up your records</b>, then use “Import a saved file” on your new device to bring everything back. If you’re logged in, your books, quotes and notes are also backed up to the server.</p>\n<h3>Where do my photos go?</h3>\n<p>On iPhone, text in your photos is read on the device itself, so photos never leave it. On Android, photos are sent through our server to Google Cloud Vision to read the text more accurately. They are not stored, and only the recognized text comes back. Without an internet connection, Android reads the text on the device instead. See the <a href=\"/nyangnyang-site/en/privacy.html\">Privacy Policy</a> for details.</p>\n<h3>Is it free?</h3>\n<p>Book records, quote capture, reading time, collecting cats, backup and the feed are all free with no limits. Only extra share-card templates, character maps with 3+ people, tag graphs with 3+ tags and the Premium cat (a special cat that stays in your cat tower) are paid — buy once and keep them forever. No subscriptions, no ads.</p>\n<h3>What happens to my purchases if I switch phones?</h3>\n<p>Tap <b>Restore purchase</b> on your new iPhone signed in with the same Apple Account, and they unlock again at no extra cost. On Android, do the same on a new phone signed in with the same Google account. Purchases don’t carry over between iPhone and Android.</p>\n<h3>How do I get a refund?</h3>\n<p>Apple processes all payments, so refunds are requested from Apple at <a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>. On Android, Google Play processes payments, so refunds are requested from Google Play in your <a href=\"https://play.google.com/store/account/orderhistory\">Google Play order history</a>. If a purchase didn’t unlock, please email us.</p>"},
      meta={'released': '', 'platform': 'iOS', 'price': {'ko': '무료 · 일부 인앱 구매', 'ja': '無料 · 一部アプリ内課金', 'en': 'Free · optional in-app purchases'}},
      pills=['iPhone · iPad · iOS 16.4+', 'Android 7.0+', '한국어 · English · 日本語'],
      ko=dict(name='냥냥서가', kind='책 구절 기록', lead='오늘 읽은 문장, 냥냥서가에 옮겨둘까요? 책 페이지를 사진으로 찍으면 문장이 그대로 기록돼요.',
              say='좋은 문장, 사진첩에 묻어 두지 말라냥',
              how='책을 펼치고 카메라로 찍으면 문장을 인식해 옮겨 적어요. 읽기 전·읽는 중·완독으로 서재를 나누고, 구절마다 메모와 단어장, 등장인물 관계도까지 남길 수 있어요. 책을 등록할 때마다 캣타워에 고양이가 한 마리씩 늘어나요.',
              note=''),
      ja=dict(name='にゃんにゃん本棚', kind='本の一節の記録', lead='今日読んだ一文を、残しておきませんか。本のページを写真に撮ると、文章がそのまま記録されます。',
              say='いい一文、カメラロールに埋もれさせないでにゃ',
              how='本を開いてカメラで撮ると、文章を読み取って書き写します。読む前・読書中・読了で本棚を分け、一節ごとのメモや登場人物の相関図も残せます。本を登録するたびに、キャットタワーのねこが一匹ずつ増えていきます。',
              note='アプリは韓国語・英語・日本語に対応しています。'),
      en=dict(name='Meow Shelf', kind='Book passage log', lead='Found a line worth keeping? Snap the page and the passage is saved as text.',
              say='Don’t let great lines get lost in your camera roll, meow',
              how='Open your book and take a photo — the passage is recognized and written out for you. Sort your shelf into to-read, reading and finished, and keep notes and even a character map for each book. Every book you add brings one more cat to your cat tower.',
              note='The app is available in Korean, English and Japanese.')),
 dict(slug='moanyang', en_name='MoaNyang', icon='assets/moanyang.png', poster='#ece8de',
      shots={l: [f'assets/shots/moanyang-{l}-{t}.webp' for t in ('entry', 'home', 'detail', 'history', 'glasses', 'cats', 'outfit')] for l in LANGS},
      promise={
        'ko': [('로그인 없이 바로 써요', '가입도 로그인도 없이 시작해요. 처음 한 장은 무료로 변환해 볼 수 있어요.'), ('기록은 내 폰에만 저장돼요', '모은 돈, 날짜별 기록, 물건 목록은 서버로 보내지 않아요. 사진은 픽셀 그림으로 바꿀 때만 AI에 보내고 저장하지 않아요.'), ('광고도 구독도 없어요', '필름 팩은 필요할 때 한 번만 사는 방식이에요. 정기 결제는 없어요.')],
        'ja': [('ログインなしですぐ使えます', '会員登録もログインも不要です。最初の1枚は無料で変換できます。'), ('記録はこの端末にだけ保存されます', 'たまったお金・日ごとの記録・ほしいものリストはサーバーに送りません。写真はドット絵に変換するときだけAIに送り、保存しません。'), ('広告もサブスクもありません', 'フィルムパックは必要なときに1回だけ購入する方式です。定期課金はありません。')],
        'en': [('Use it without logging in', 'No sign-up, no login. Your first conversion is free.'), ('Your records stay on your phone', 'Your savings, daily log and wish list are never sent to a server. A photo goes to AI only while it’s turned into pixel art, and isn’t stored.'), ('No ads, no subscriptions', 'Buy a film pack once, only when you need it. No recurring charges.')],
      },
      store=[('App Store', 'https://apps.apple.com/{cc}/app/id6819154609'), ('Google Play', 'https://play.google.com/store/apps/details?id=io.github.sokurihj.moanyang&amp;hl={hl}')],
      legal={'privacy': {'ko': '/moanyang-site/privacy.html', 'ja': '/moanyang-site/ja/privacy.html', 'en': '/moanyang-site/en/privacy.html'}},
      meta={'released': '', 'platform': 'iOS', 'price': {'ko': '무료 · 필름 팩 인앱 구매', 'ja': '無料 · フィルムパックはアプリ内課金', 'en': 'Free · film packs in-app'}},
      pills=['iPhone · iOS 16+', 'Android 7.0+', '한국어 · English · 日本語'],
      faq={"ko": "<h3>기록은 어디에 저장되나요?</h3>\n<p>모은 돈, 날짜별 기록, 물건 목록은 모두 내 기기에만 저장돼요. 서버에는 보내지 않아서 앱을 삭제하면 기록도 함께 사라져요. 앱을 지우거나 폰을 바꾸기 전에 <b>설정 → 백업 파일 만들기</b>로 파일을 저장해 두면, 그 파일로 언제든 되살릴 수 있어요.</p>\n<h3>필름이 뭔가요?</h3>\n<p>물건 사진을 픽셀 그림으로 바꿀 때 한 장씩 쓰여요. 처음 한 장은 무료이고, 그 뒤로는 필름 팩을 사서 쓸 수 있어요. 변환에 실패하면 필름은 돌아와요.</p>\n<h3>앱을 지웠다 다시 깔면 필름은 어떻게 되나요?</h3>\n<p>그대로 남아 있어요. 필름은 아이폰 키체인에 보관된 번호로 관리돼서 다시 설치해도 이어지고, iCloud 키체인을 켜 두면 같은 Apple 계정의 새 아이폰으로도 넘어가요. 결제했는데 필름이 들어오지 않았다면 결제한 날짜와 상품을 적어 메일로 알려 주세요.</p>\n<h3>사진은 어디로 보내지나요?</h3>\n<p>픽셀 그림으로 바꾸기 위해 외부 AI 서비스(fal.ai)로 보내지고, 저장되지 않아요. 자세한 내용은 <a href=\"/moanyang-site/privacy.html\">개인정보 처리방침</a>에 있어요.</p>\n<h3>환불은 어떻게 하나요?</h3>\n<p>결제는 Apple이 처리해서 환불도 Apple에 요청해야 해요. <a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>에서 신청할 수 있어요.</p>", "ja": "<h3>記録はどこに保存されますか？</h3>\n<p>たまったお金、日ごとの記録、ほしいものリストはすべてこの端末にのみ保存されます。サーバーには送られないため、アプリを削除すると記録も消えます。アプリの削除や機種変更の前に<b>設定 → バックアップファイルを作る</b>でファイルを保存しておけば、そのファイルからいつでも戻せます。</p>\n<h3>フィルムとは何ですか？</h3>\n<p>写真をドット絵に変換するときに1枚ずつ使います。最初の1枚は無料で、その後はフィルムパックを購入して使えます。変換に失敗した場合、フィルムは戻ります。</p>\n<h3>アプリを入れ直すとフィルムはどうなりますか？</h3>\n<p>そのまま残ります。フィルムはiPhoneのキーチェーンに保管した番号で管理しているため、再インストールしても引き継がれ、iCloudキーチェーンをオンにしていれば同じApple アカウントの新しいiPhoneにも引き継がれます。購入後にフィルムが届かない場合は、購入日と商品を添えてメールでお問い合わせください。</p>\n<h3>写真はどこに送られますか？</h3>\n<p>ドット絵に変換するため外部のAIサービス（fal.ai）に送信され、保存されません。詳しくは<a href=\"/moanyang-site/ja/privacy.html\">プライバシーポリシー</a>をご確認ください。</p>\n<h3>返金するには？</h3>\n<p>決済はAppleが行うため、返金もAppleにご請求ください。<a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>から申請できます。</p>", "en": "<h3>Where are my records stored?</h3>\n<p>Your savings, daily log, and wish list are stored only on this device. They aren’t sent to a server, so deleting the app deletes them too. Before deleting the app or switching phones, save a file with <b>Settings → Make a backup file</b> — you can restore from it anytime.</p>\n<h3>What are films?</h3>\n<p>One film is used each time a photo is turned into pixel art. Your first film is free; after that you can buy film packs. If a conversion fails, the film is returned.</p>\n<h3>What happens to my films if I reinstall the app?</h3>\n<p>They stay. Films are tied to a number kept in your iPhone’s Keychain, so they carry over when you reinstall — and to a new iPhone on the same Apple Account if iCloud Keychain is on. If films didn’t arrive after a purchase, email us with the purchase date and product.</p>\n<h3>Where do my photos go?</h3>\n<p>They’re sent to an external AI service (fal.ai) to make the pixel art and aren’t stored. See the <a href=\"/moanyang-site/en/privacy.html\">Privacy Policy</a> for details.</p>\n<h3>How do I get a refund?</h3>\n<p>Apple processes all payments, so refunds are requested from Apple at <a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>.</p>"},
      ko=dict(name='모아냥', kind='안 쓴 돈 저금', lead='커피 한 잔, 택시 한 번. 오늘 아낀 돈을 적으면 찍어 둔 물건 사진이 모은 만큼 색으로 차올라요.',
              say='아낀 돈이 숫자로만 남으면 금방 잊는다냥',
              how='하루 한 번 안 쓴 돈을 동전과 지폐로 적어요. 갖고 싶은 물건을 찍으면 AI가 픽셀 그림 폴라로이드로 바꿔 보드에 붙이고, 모은 만큼 아래에서부터 색이 차올라요. 물건을 사면 코인이 생겨 고양이에게 모자·목걸이·안경을 씌워 줄 수 있어요.',
              note=''),
      ja=dict(name='モアニャン', kind='使わなかったお金の貯金', lead='コーヒー1杯、タクシー1回。今日節約したお金を記録すると、撮っておいたほしいものの写真が、たまったぶんだけ色づきます。',
              say='節約したお金、数字だけだとすぐ忘れちゃうにゃ',
              how='使わなかったお金を、1日1回、硬貨とお札で記録します。ほしいものを撮るとAIがドット絵のインスタント写真にしてボードに貼り、たまったぶんだけ下から色づいていきます。買うとコインがもらえて、ねこに帽子・ネックレス・メガネをつけてあげられます。',
              note=''),
      en=dict(name='MoaNyang', kind='Save what you didn’t spend', lead='A coffee here, a cab ride there. Log what you saved today, and the photo of what you want fills with color as you go.',
              say='Saved money is easy to forget when it’s just a number, meow',
              how='Once a day, tap coins and bills to log what you didn’t spend. Snap something you want and AI turns it into a pixel-art snapshot pinned to your board — and it fills with color from the bottom as you save. Buy it and you earn coins to dress your cat in hats, necklaces and glasses.',
              note='')),

 dict(slug='mureonyang', en_name='PinCubby', icon='assets/pincubby.png', poster='#ede7e3',
      # 아이폰 앱스토어 2.4 사진 8장(docs/appstore-screenshots/iphone)을 가로 600px webp로 줄인 것
      shots={l: [f'assets/shots/mureonyang-{l}-v24-{i}.webp' for i in range(1, 9)] for l in LANGS},
      promise={
        'ko': [('로그인 없이 바로 써요', '가입도 계정도 없어요. 설치하면 바로 시작해요.'), ('내 기록은 내 기기와 iCloud에만 저장돼요', '우리 서버로 보내지 않고, 함께 쓰는 항목은 초대한 사람과만 나눠요. 클립보드는 저장하려고 누를 때만 읽고, 캘린더는 허용했을 때만 기기 안에서 읽어요.'), ('광고도 추적도 없어요', '모든 기능이 무료예요. 후원은 선택이에요.')],
        'ja': [('ログインなしですぐ使えます', '会員登録もアカウントも不要です。インストールしたらすぐ始められます。'), ('記録は端末とiCloudだけに保存されます', '運営者のサーバーには送りません。共有した項目は、招待した人にだけ表示されます。クリップボードは保存のために操作したときだけ、カレンダーは許可したときだけ端末の中で読み取ります。'), ('広告もトラッキングもありません', 'すべての機能が無料です。応援は任意です。')],
        'en': [('Use it without logging in', 'No sign-up, no account. Just install and go.'), ('Your records stay on your devices and in iCloud', 'Nothing goes to our servers, and shared items are seen only by the people you invite. The clipboard is read only when you choose to save, and your calendar only if you allow it, on your device.'), ('No ads, no tracking', 'Everything is free. Tips are optional.')],
      },
      free={'ko': '무료 · 광고 없음 · 로그인 필요 없음', 'ja': '無料 · 広告なし · ログイン不要', 'en': 'Free · No ads · No sign-in needed'},
      alts={'ko': ['링크와 메모를 폴더에 차곡차곡 모아요', '가계부도 달력으로 한눈에 봐요. 혼자서도, 가족과 함께도 써요', '캘린더 앱 일정까지 한 달력에서 봐요. 반복·음력·공휴일·알림', '마스킹테이프와 내 사진 오린 스티커로 하루를 꾸며요', '내 스티커는 투명 지퍼 파우치에. 기울이면 굴러가고 손으로 던지며 놀아요', '장보기 목록을 같이 체크해요. 함께 쓰는 할 일 목록', '홈 화면 위젯으로 달력·일력·할 일·폴더를 바로 확인해요', '사진·스캔·음성 녹음도 메모로 남겨요. 녹음은 기기 안에서 글자로 바꿔요'],
            'ja': ['リンクとメモを、フォルダにきれいにまとめます', '家計簿もカレンダーでひと目で確認。ひとりでも、家族といっしょでも', 'カレンダーアプリの予定もひとつのカレンダーに。繰り返し・旧暦・祝日・通知', 'マスキングテープや切り抜いた写真のステッカーで、1日をデコれます', 'ステッカーは透明なジッパーポーチに。傾けると転がり、指で投げて遊べます', '買い物リストをいっしょにチェック。共有できるやることリスト', 'ホーム画面のウィジェットで、カレンダー・日めくり・やること・フォルダをすぐ確認', '写真・スキャン・音声録音もメモに。録音は端末の中で文字にします'],
            'en': ['Links and notes, neatly sorted into folders', 'See your spending on a calendar, on your own or together with family', 'Events from the Calendar app show up in the same calendar, with repeats, lunar dates, holidays and alerts', 'Decorate your day with washi tape and stickers cut from your own photos', 'Your stickers sit in a clear zipper pouch. Tilt to roll them and drag to toss them', 'Check off a shopping list together with shared to-do lists', 'Home Screen widgets show your calendar, daily page, to-dos and folders at a glance', 'Photos, scans and voice recordings become notes. Recordings are turned into text on your device']},
      store=[('App Store', 'https://apps.apple.com/{cc}/app/id6830474898')],
      legal={'privacy': {'ko': '/mureonyang/privacy.html', 'ja': '/ja/mureonyang/privacy.html', 'en': '/en/mureonyang/privacy.html'}},
      faq={"ko": "<h3>복사한 내용을 읽나요?</h3>\n<p>복사할 때는 웹 주소처럼 보이는지만 확인하고 내용은 읽지 않아요. 저장하려고 폴더를 고르거나 발바닥 버튼을 누를 때만 내용을 읽고, 웹 주소만 저장해요.</p>\n<h3>링크와 메모는 어디에 저장되나요?</h3>\n<p>링크·메모·일정·할 일·가계부는 내 기기와 내 iCloud에 저장돼요. 함께 쓰는 항목은 초대한 사람도 볼 수 있어요. Mac, iPhone, iPad가 같은 Apple 계정의 iCloud로 이어지고, 우리 서버로는 보내지 않아서 개발자도 볼 수 없어요. iCloud에 로그인하지 않았거나 iCloud 저장 공간이 가득 차면 그 기기에만 저장돼서, 앱을 지우면 링크도 함께 사라질 수 있어요.</p>\n<h3>iPhone과 iPad에서는 어떻게 저장하나요?</h3>\n<p>복사한 링크는 발바닥 버튼을 눌러 붙여넣고, Safari나 크롬 같은 앱에서는 공유 버튼으로 바로 저장해요.</p>\n<h3>캘린더 접근을 꼭 허용해야 하나요?</h3>\n<p>아니요. 허용하지 않아도 앱은 그대로 쓸 수 있어요. 허용하면 캘린더 앱의 일정과 공휴일이 PinCubby 달력에 같이 보이고, 앱 안에서 고칠 수 있어요. 일정은 기기 안에서만 읽고 우리 서버로 보내지 않아요.</p>\n<h3>스티커 꾸미기와 위젯은 어디서 쓰나요?</h3>\n<p>iPhone과 iPad에서 쓸 수 있어요. 스티커와 마스킹테이프로 날짜를 꾸미고, 홈 화면·잠금화면 위젯으로 달력·일력·메모를 확인해요. Mac 달력에는 꾸민 칸이 보이기만 해요.</p>\n<h3>후원을 해야 쓸 수 있나요?</h3>\n<p>아니요. 모든 기능이 무료예요. 고양이에게 간식을 선물하는 후원은 선택이에요.</p>\n<h3>개발자에게 연락하려면요?</h3>\n<p>앱 안의 편지로 보내 주세요. iPhone과 iPad는 홈 화면 오른쪽 위의 봉투 버튼, Mac은 설정 &gt; 편지에 있어요. 편지에는 연락처가 담기지 않으니, 답장이 필요하면 아래 문의 메일로 보내 주세요.</p>",
           "ja": "<h3>コピーした内容を読み取りますか？</h3>\n<p>コピーしたときは、URLかどうかだけを確認し、内容は読み取りません。保存のためにフォルダを選んだり肉球ボタンを押したりしたときだけ内容を読み取り、保存するのはURLだけです。</p>\n<h3>リンクとメモはどこに保存されますか？</h3>\n<p>リンク・メモ・予定・やること・家計簿は端末と自分のiCloudに保存されます。共有した項目は、招待した人も見られます。Mac・iPhone・iPadが同じApple AccountのiCloudでつながり、運営者のサーバーには送らないので、開発者にも見えません。iCloudにサインインしていない場合やiCloudのストレージがいっぱいの場合は端末にだけ保存されるため、アプリを削除するとリンクも消えることがあります。</p>\n<h3>iPhone・iPadではどうやって保存しますか？</h3>\n<p>コピーしたリンクは肉球ボタンでペーストし、Safariなど他のアプリでは共有ボタンからそのまま保存できます。</p>\n<h3>カレンダーへのアクセスは許可が必要ですか？</h3>\n<p>いいえ。許可しなくてもアプリはそのまま使えます。許可すると、カレンダーアプリの予定や祝日がPinCubbyのカレンダーにも表示され、アプリ内で編集できます。予定は端末の中でのみ読み取り、運営者のサーバーには送りません。</p>\n<h3>ステッカーやウィジェットはどこで使えますか？</h3>\n<p>iPhoneとiPadで使えます。ステッカーやマスキングテープで日付を飾り、ホーム画面・ロック画面のウィジェットでカレンダー・日めくり・メモを確認できます。Macのカレンダーでは、飾った日が表示されるだけです。</p>\n<h3>応援しないと使えませんか？</h3>\n<p>いいえ。すべての機能が無料です。ねこにおやつをプレゼントする応援は任意です。</p>\n<h3>開発者に連絡するには？</h3>\n<p>アプリの手紙から送ってください。iPhone・iPadはホーム画面右上の封筒ボタン、Macは設定 &gt; 手紙にあります。手紙には連絡先が含まれないため、返信が必要な場合は下のお問い合わせメールに送ってください。</p>",
           "en": "<h3>Does it read what I copy?</h3>\n<p>When you copy, the app only checks whether it looks like a web address; it doesn’t read what you copied. It reads the content only when you pick a folder or tap the paw button to save, and it saves only the web address.</p>\n<h3>Where are my links and notes stored?</h3>\n<p>Links, notes, events, to-dos and ledgers are stored on your devices and in your own iCloud. Items you share can also be seen by the people you invite. Mac, iPhone and iPad sync through the iCloud of your Apple Account. Nothing goes to our servers, so even the developer can’t see them. If you’re not signed in to iCloud or your iCloud storage is full, links are saved only on that device and may be lost if you delete the app.</p>\n<h3>How do I save on iPhone or iPad?</h3>\n<p>Tap the paw button to paste a copied link, or use the Share button in Safari, Chrome and other apps.</p>\n<h3>Do I have to allow Calendar access?</h3>\n<p>No. The app works fine without it. If you allow it, events and holidays from the Calendar app show up in PinCubby’s calendar and you can edit them in the app. Events are read only on your device and never sent to our servers.</p>\n<h3>Where can I use stickers and widgets?</h3>\n<p>On iPhone and iPad. Decorate days with stickers and washi tape, and check your calendar, daily page and memos from Home Screen and Lock Screen widgets. On Mac, decorated days are shown in the calendar but can’t be edited.</p>\n<h3>Do I need to tip to use it?</h3>\n<p>No. Everything is free. Giving the cat a treat is optional.</p>\n<h3>How do I contact the developer?</h3>\n<p>Send a letter from the app: the envelope button at the top right of the home screen on iPhone and iPad, or Settings &gt; Letter on Mac. Letters don’t include your contact details, so if you’d like a reply, please email us at the address below.</p>"},
      meta={'released': '', 'platform': 'iOS · iPadOS · macOS', 'price': {'ko': '무료 · 후원은 선택', 'ja': '無料 · 応援は任意', 'en': 'Free · optional tips'}},
      pills=['iPhone · iPad · iOS 26+', 'Mac · macOS 27+', '한국어 · English · 日本語'],
      ko=dict(name='PinCubby', kind='링크·메모·일정 정리', lead='링크를 복사하면 고양이가 물어다 줘요. 메모도 일정도 가계부도 한곳에 모아요.',
              say='복사한 링크, 잃어버리지 말라냥',
              how='Mac에서는 바탕화면에 고양이가 살아요. 웹 주소를 복사하면 말풍선이 뜨고, 폴더를 고르면 저장돼요. iPhone과 iPad에서는 발바닥 버튼으로 붙여넣거나 공유 버튼으로 바로 저장해요. 링크 옆에 메모도 적고, iPhone과 iPad에서는 사진·문서 스캔·음성 녹음·스크린샷 속 글자도 메모로 남겨요. 달력에는 내 일정과 공휴일, 캘린더 앱의 일정이 같이 보이고, 스티커와 마스킹테이프로 날짜를 꾸며요. 가계부에는 수입과 지출을 적어 한 달을 달력으로 한눈에 보고, 할 일은 그룹으로 묶어 정리해요. 달력·가계부·할 일 목록은 초대한 가족이나 친구와 함께 쓸 수 있어요. 홈 화면·잠금화면 위젯으로 바로 확인하고, Mac, iPhone, iPad는 내 iCloud로 이어져요.',
              note=''),
      ja=dict(name='PinCubby', kind='リンク・メモ・予定の整理', lead='コピーしたリンクを、ねこがくわえてきます。メモも予定も家計簿も、ひとつの場所に。',
              say='コピーしたリンク、なくさないでにゃ',
              how='Macではデスクトップにねこが住んでいます。リンクをコピーすると吹き出しが出て、フォルダを選ぶだけで保存。iPhone・iPadでは肉球ボタンでペーストしたり、ほかのアプリの共有ボタンからそのまま保存したりできます。リンクにメモも添えられ、iPhone・iPadでは写真・書類のスキャン・音声録音・スクリーンショットの文字もメモにできます。カレンダーには自分の予定や祝日、カレンダーアプリの予定がいっしょに表示され、ステッカーやマスキングテープで日付を飾れます。家計簿には収入と支出を書いて、ひと月をカレンダーでひと目で確認。やることはグループにまとめられます。カレンダー・家計簿・やることリストは、招待した家族や友だちといっしょに使えます。ホーム画面・ロック画面のウィジェットですぐ確認でき、Mac・iPhone・iPadは自分のiCloudで同期されます。',
              note='アプリは韓国語・英語・日本語に対応しています。'),
      en=dict(name='PinCubby', kind='Links, notes and events', lead='Copy a link and the cat fetches it. Notes, events and spending live here too.',
              say='Don’t lose the links you copy, meow',
              how='On Mac, a cat lives on your desktop. Copy a web address and a speech bubble pops up; pick a folder and the link is saved. On iPhone and iPad, tap the paw button to paste, or save straight from the Share button in other apps. Add notes next to your links, and on iPhone and iPad turn photos, document scans, voice recordings and text in screenshots into notes. Your calendar shows your own events, holidays and events from the Calendar app, and you can decorate days with stickers and washi tape. Track income and spending in the ledger and see your month on a calendar, and keep your to-dos in groups. You can share calendars, ledgers and to-do lists with family or friends you invite. Check it all from Home Screen and Lock Screen widgets. Mac, iPhone and iPad stay in sync through your own iCloud.',
              note='The app is available in Korean, English and Japanese.')),

 dict(slug='nyancorder', en_name='Nyancorder', icon='assets/nyancorder.png', poster='#f6dfe0',
      store=[('App Store', 'https://apps.apple.com/{cc}/app/id6825653409'), ('Google Play', 'https://play.google.com/store/apps/details?id=io.github.sokurihj.camcorder&amp;hl={hl}')],
      shots={l: [f'assets/shots/nyancorder-{l}-{i}.webp' for i in range(1, 9)] for l in LANGS},
      promise={
        'ko': [('로그인 없이 바로 써요', '가입도 계정도 없어요. 열자마자 바로 찍어요.'), ('사진과 영상은 내 폰에서만 처리돼요', '필터는 기기 안에서 입혀지고, 찍은 건 사진 앱에 저장돼요. 서버로 보내지 않아요.'), ('광고도 구독도 없어요', '홈비디오·흑백은 무료예요. 나머지 필터는 한 번만 사면 계속 써요.')],
        'ja': [('ログインなしですぐ使えます', '会員登録もアカウントも不要です。開いたらすぐ撮れます。'), ('写真と動画は端末の中だけで処理されます', 'フィルターは端末内でかけられ、撮ったものは写真アプリに保存されます。サーバーには送りません。'), ('広告もサブスクもありません', 'ホームビデオとモノクロは無料。ほかのフィルターは一度の購入でずっと使えます。')],
        'en': [('Use it without logging in', 'No sign-up, no account. Open it and start shooting.'), ('Photos and videos stay on your phone', 'Filters are applied on your device, and your shots are saved to the Photos app. Nothing goes to a server.'), ('No ads, no subscriptions', 'Home Video and B&W are free. The other filters unlock with a one-time purchase.')],
      },
      free={'ko': '무료로 시작 · 광고 없음 · 로그인 필요 없음', 'ja': '無料で始められます · 広告なし · ログイン不要', 'en': 'Free to start · No ads · No sign-in needed'},
      alts={'ko': ['화질은 옛날 캠코더, 화면은 고양이. 톡은 사진, 꾹은 영상', '분홍 젤리? 치즈냥? 골라 쓰세요. 내 마음대로 고르는 카메라 색', '필름 롤에 차곡차곡. 36장씩 모아 보는 사진과 영상', '찍자마자 바로 자랑. Instagram 스토리로 바로 공유', '필터 7종, 다이얼로 드르륵. 홈비디오·흑백은 무료', '초록빛 나이트샷도 있어요. 찍은 건 Instagram 스토리로 바로 공유', '일회용 카메라 감성. 플래시 터진 듯 밝고 따뜻하게', '필름 느낌 그대로. 빛바랜 색과 필름 스크래치'], 'en': ['Old-camcorder look, cat-themed screen! Tap for photos, hold for videos', 'Pink Paw or Cheese Cat? Pick your camera color', 'Saved on film rolls. Photos and videos, 36 per roll', 'Snap it, show it off! Share straight to Instagram Stories', '7 filters on a clicky dial. Home Video and B&W are free', 'Even a green Night Shot! Share straight to Instagram Stories', 'Disposable camera vibes! Bright, warm, flash-lit look', 'Film look, just like that! Faded color and film scratches'], 'ja': ['昔のビデオカメラ画質、画面はねこデザイン。タップで写真、長押しで動画', 'ピンク肉球？茶トラ？選べます。カメラの色はお好みで', 'フィルムロールにたまっていく。写真と動画を36枚ずつ', '撮ってすぐシェア。Instagramストーリーにすぐ共有', 'フィルター7種類、ダイヤルでカチカチ。ホームビデオとモノクロは無料', '緑色のナイトショットもあります。Instagramストーリーにすぐ共有', '使い捨てカメラ風に撮れます。フラッシュを焚いたような明るさ', 'フィルム写真のような仕上がり。色あせた風合いとフィルムの傷']},
      legal={'privacy': {'ko': '/nyancorder/privacy.html', 'ja': '/ja/nyancorder/privacy.html', 'en': '/en/nyancorder/privacy.html'}},
      faq={"ko": "<h3>무료로 쓸 수 있나요?</h3>\n<p>홈비디오·흑백 필터는 무료예요. 나머지 5종도 써 볼 수 있지만, 구매하기 전까지는 사진과 영상에 로고가 붙어요. 한 번 구매하면 7종 모두 로고 없이 계속 쓸 수 있어요.</p>\n<h3>사진과 영상은 어떻게 찍나요?</h3>\n<p>셔터를 톡 누르면 사진, 꾹 누르고 있으면 영상이 찍혀요. 폰을 가로로 들면 가로로 찍혀요.</p>\n<h3>찍은 건 어디에 저장되나요?</h3>\n<p>기기의 사진 앱(안드로이드는 갤러리)에 저장돼요. 필터는 기기 안에서 입혀지고, 서버로는 보내지 않아요. 앱의 필름 롤에서 36장씩 모아 볼 수도 있어요.</p>\n<h3>인스타그램 스토리에 바로 올릴 수 있나요?</h3>\n<p>네. 찍은 뒤 Instagram 스토리 버튼을 누르면 인스타그램으로 바로 넘어가요.</p>",
           "ja": "<h3>無料で使えますか？</h3>\n<p>ホームビデオとモノクロのフィルターは無料です。ほかの5種類も試せますが、購入するまでは写真と動画にロゴが入ります。一度購入すれば、7種類すべてをロゴなしでずっと使えます。</p>\n<h3>写真と動画はどうやって撮りますか？</h3>\n<p>シャッターをタップすると写真、長押しすると動画が撮れます。スマホを横にすると横向きで撮れます。</p>\n<h3>撮ったものはどこに保存されますか？</h3>\n<p>端末の写真アプリ（Androidではギャラリー）に保存されます。フィルターは端末の中でかけられ、サーバーには送りません。アプリのフィルムロールで36枚ずつまとめて見ることもできます。</p>\n<h3>Instagramのストーリーズにすぐ投稿できますか？</h3>\n<p>はい。撮影後にInstagramストーリーのボタンを押すと、Instagramにそのまま移動します。</p>",
           "en": "<h3>Is it free?</h3>\n<p>The Home Video and B&amp;W filters are free. You can try the other five too, but a logo is added to your photos and videos until you buy them. One purchase unlocks all seven without the logo, for good.</p>\n<h3>How do I take photos and videos?</h3>\n<p>Tap the shutter for a photo, or hold it to record a video. Turn your phone sideways to shoot in landscape.</p>\n<h3>Where are my shots saved?</h3>\n<p>In your device’s Photos app (the Gallery on Android). Filters are applied on your device, and nothing is sent to a server. You can also browse them in the app as film rolls of 36.</p>\n<h3>Can I post straight to Instagram Stories?</h3>\n<p>Yes. After you shoot, tap the Instagram Story button and it opens right in Instagram.</p>"},
      meta={'released': '', 'platform': 'iOS', 'price': {'ko': '무료 · 전체 필터 한 번 구매', 'ja': '無料 · 全フィルターは買い切り', 'en': 'Free · all filters with a one-time purchase'}},
      pills=['iPhone · iOS 17+', 'Android 10+', '한국어 · English · 日本語'],
      ko=dict(name='냥코더', kind='레트로 캠코더 카메라', lead='옛날 캠코더 화질에 고양이 테마 카메라. 필터 7종을 다이얼로 드르륵 돌려 골라요.',
              say='찍기만 해도 추억 느낌이다냥',
              how='셔터를 톡 누르면 사진, 꾹 누르면 영상이 찍혀요. 홈비디오·흑백·일회용·디카·필름·나이트샷·지지직, 필터 7종은 다이얼을 돌리거나 화면을 옆으로 밀어서 골라요. 분홍 젤리와 치즈냥 중에 카메라 색을 고르고, 찍은 사진과 영상은 36장짜리 필름 롤에 모아 봐요. 플래시, 3초·10초 타이머, 화면을 눌러 초점 맞추기, 1×·2× 배율, 3분할 격자, 볼륨 버튼 촬영도 돼요. 찍은 것은 사진 앱에 저장되고, Instagram 스토리로 바로 공유할 수 있어요. 폰을 가로로 들면 가로로 찍혀요.',
              note=''),
      ja=dict(name='ニャンコーダー', title_size='38px', kind='レトロなビデオカメラ', lead='昔のビデオカメラ画質に、ねこデザインのカメラ。7つのフィルターをダイヤルで選べます。',
              say='撮るだけで思い出っぽくなるにゃ',
              how='シャッターをタップすると写真、長押しすると動画。ホームビデオ・モノクロ・使い捨て・デジカメ・フィルム・ナイトショット・グリッチの7種類のフィルターは、ダイヤルを回すか画面を横にスワイプして選びます。カメラの色はピンク肉球と茶トラから選べ、撮った写真と動画は36枚撮りのフィルムロールにまとめて表示されます。フラッシュ、3秒・10秒タイマー、タップでピント合わせ、1×・2×ズーム、3分割グリッド、音量ボタン撮影も使えます。撮ったものは写真アプリに保存され、Instagramのストーリーズにもすぐ共有できます。スマホを横にすると横向きで撮れます。',
              note='アプリは韓国語・英語・日本語に対応しています。'),
      en=dict(name='Nyancorder', kind='Retro camcorder camera', lead='Old-camcorder pictures with a cat-themed camera. Turn the dial to pick from 7 filters.',
              say='Every shot feels like an old memory, meow',
              how='Tap the shutter for a photo, hold it for a video. Pick from 7 filters by turning the dial or swiping: Home Video, B&W, Disposable, Digicam, Film, Night Shot and Glitch. Choose your camera color, Pink Paw or Cheese Cat, and browse your photos and videos as 36-frame film rolls. There is also a flash, a 3s or 10s timer, tap to focus, 1×/2× zoom, a rule-of-thirds grid and volume button shutter. Your shots are saved to the Photos app and can go straight to Instagram Stories. Turn your phone sideways to shoot in landscape.',
              note='The app is available in Korean, English and Japanese.')),

 dict(slug='walknyang', en_name='WalkNyang', icon='assets/walknyang.png', poster='#d8edde',
      shots={l: [f'assets/shots/walknyang-{l}-{i}.webp' for i in range(1, 6)] for l in LANGS},
      promise={
        'ko': [('로그인 없이 바로 써요', '가입도 계정도 없어요. 설치하면 바로 찍고 모아요.'), ('위치와 산책 기록은 내 폰에만', '만난 장소와 걸은 길은 서버로 보내지 않아요. 사진은 알아볼 때만 AI에 보내고 저장하지 않아요.'), ('광고도 구독도 없어요', '매일 3장은 무료예요. 더 찍고 싶을 때만 필름을 사면 돼요.')],
        'ja': [('ログインなしですぐ使えます', '会員登録もアカウントも不要です。インストールしたらすぐ撮って集められます。'), ('位置情報とさんぽの記録はこの端末だけに', '出会った場所や歩いた道はサーバーに送りません。写真は調べるときだけAIに送り、保存しません。'), ('広告もサブスクもありません', '毎日3枚は無料。もっと撮りたいときだけフィルムを購入できます。')],
        'en': [('Use it without logging in', 'No sign-up, no account. Install it and start collecting.'), ('Location and walks stay on your phone', 'Where you met friends and the routes you walked are never sent to a server. Photos go to AI only to be identified, and aren’t stored.'), ('No ads, no subscriptions', '3 photos a day are free. Buy film only when you want more.')],
      },
      free={'ko': '무료로 시작 · 광고 없음 · 로그인 필요 없음', 'ja': '無料で始められます · 広告なし · ログイン不要', 'en': 'Free to start · No ads · No sign-in needed'},
      store=[('App Store', 'https://apps.apple.com/{cc}/app/id6834338984')],
      legal={'privacy': {'ko': '/walknyang/privacy.html', 'ja': '/ja/walknyang/privacy.html', 'en': '/en/walknyang/privacy.html'}},
      faq={"ko": "<h3>로그인해야 쓸 수 있나요?</h3>\n<p>아니요. 가입도 계정도 없어요. 설치하면 바로 찍고 모을 수 있어요.</p>\n<h3>무료로 몇 장 찍을 수 있나요?</h3>\n<p>매일 3장까지 무료로 알아볼 수 있고, 무료 장수는 매일 자정에 다시 차요. 더 찍고 싶으면 필름을 사서 쓰면 돼요. 필름 1장으로 사진 1장을 알아봐요. 동물·식물이 없는 사진이거나 AI가 잘 모르겠다고 답한 사진은 장수가 줄지 않아요.</p>\n<h3>폰을 바꾸면 필름은 어떻게 되나요?</h3>\n<p>필름은 아이폰 키체인에 보관된 번호로 관리돼서, 같은 폰에서는 앱을 지웠다 다시 깔아도 이어져요. 다른 폰으로는 자동으로 넘어가지 않아요. 남은 필름을 옮기고 싶으면 구매한 날짜와 상품을 적어 메일로 알려 주세요.</p>\n<h3>찍은 사진은 어디로 보내지나요?</h3>\n<p>동물·식물을 알아보기 위해 뷰파인더 네모 안의 사진만 우리 서버를 거쳐 외부 AI 서비스(Google)로 보내요. 우리 서버는 사진을 저장하지 않아요. 자세한 내용은 <a href=\"/walknyang/privacy.html\">개인정보 처리방침</a>에 있어요.</p>\n<h3>위치와 산책 기록은 어디에 저장되나요?</h3>\n<p>친구를 만난 장소와 걸은 길은 내 폰에만 저장되고 서버로 보내지 않아요. 앱을 지우기 전이나 폰을 바꿀 때는 <b>설정 → 기록 백업</b>으로 파일을 만들어 두면 새 폰에서 불러올 수 있어요.</p>\n<h3>환불은 어떻게 하나요?</h3>\n<p>결제는 Apple이 처리해서 환불도 Apple에 요청해야 해요. <a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>에서 신청할 수 있어요. 결제했는데 필름이 들어오지 않았다면 메일로 알려 주세요.</p>", "ja": "<h3>ログインしないと使えませんか？</h3>\n<p>いいえ。会員登録もアカウントも不要です。インストールしたらすぐに撮って集められます。</p>\n<h3>無料で何枚撮れますか？</h3>\n<p>毎日3枚まで無料で調べられ、無料の枚数は毎日0時にリセットされます。もっと撮りたいときはフィルムを購入できます。フィルム1枚で写真1枚を調べます。動物や植物が写っていない写真や、AIがよくわからないと答えた写真では枚数は減りません。</p>\n<h3>機種変更するとフィルムはどうなりますか？</h3>\n<p>フィルムはiPhoneのキーチェーンに保管した番号で管理しているため、同じiPhoneならアプリを入れ直しても引き継がれます。別の端末には自動では移りません。残りのフィルムを移したい場合は、購入日と商品を添えてメールでお問い合わせください。</p>\n<h3>撮った写真はどこに送られますか？</h3>\n<p>動物や植物を調べるため、ファインダーの枠内の写真だけを運営者のサーバー経由で外部のAIサービス（Google）に送ります。運営者のサーバーは写真を保存しません。詳しくは<a href=\"/ja/walknyang/privacy.html\">プライバシーポリシー</a>をご確認ください。</p>\n<h3>位置情報とさんぽの記録はどこに保存されますか？</h3>\n<p>出会った場所と歩いた道はこのiPhoneにだけ保存され、サーバーには送りません。アプリを削除する前や機種変更のときは、<b>設定 → 記録のバックアップ</b>でファイルを作っておけば新しい端末で読み込めます。</p>\n<h3>返金するには？</h3>\n<p>決済はAppleが行うため、返金もAppleにご請求ください。<a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>から申請できます。購入したのにフィルムが届かない場合はメールでお知らせください。</p>", "en": "<h3>Do I need to log in?</h3>\n<p>No. No sign-up, no account. Install it and start snapping and collecting.</p>\n<h3>How many photos can I take for free?</h3>\n<p>You can identify 3 photos free every day, and the free count resets at midnight. Want more? Buy film — one film identifies one photo. Photos with no animal or plant, or ones the AI isn’t sure about, don’t use up your count.</p>\n<h3>What happens to my film if I switch phones?</h3>\n<p>Film is tied to a number kept in your iPhone’s Keychain, so it stays if you reinstall the app on the same iPhone. It doesn’t move to another phone automatically. To move your remaining film, email us with the purchase date and product.</p>\n<h3>Where do my photos go?</h3>\n<p>To identify animals and plants, only the photo inside the viewfinder frame is sent through our server to an external AI service (Google). Our server doesn’t store photos. See the <a href=\"/en/walknyang/privacy.html\">Privacy Policy</a> for details.</p>\n<h3>Where are my location and walks stored?</h3>\n<p>The places you meet friends and the routes you walk are stored only on your phone and never sent to a server. Before deleting the app or switching phones, make a file with <b>Settings → Backup</b> and import it on your new phone.</p>\n<h3>How do I get a refund?</h3>\n<p>Apple processes all payments, so refunds are requested from Apple at <a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>. If film didn’t arrive after a purchase, please email us.</p>"},
      meta={'released': '', 'platform': 'iOS', 'price': {'ko': '무료 · 필름 인앱 구매', 'ja': '無料 · フィルムはアプリ内課金', 'en': 'Free · film in-app'}},
      pills=['iPhone · iOS 16.4+', '한국어 · English · 日本語'],
      ko=dict(name='산책냥', kind='산책 동물·식물 도감', lead='산책하다 만난 고양이, 길가의 꽃, 나뭇가지 위의 새. 찰칵 찍으면 이름을 알려 주고 나만의 스티커 도감에 붙여 줘요.',
              say='오늘 산책에선 누굴 만났냥',
              how='카메라로 동물과 식물을 찍으면 AI가 무엇인지 알아보고, 주인공만 오려 낸 스티커로 도감에 붙여 줘요. 골목 단골들, 날개 달린 이웃, 길가의 작은 꽃까지 아홉 개의 선반을 채워 보세요. 산책을 시작하면 걸은 곳이 점 지구본 지도에 하나씩 칠해지고, 칠해진 점을 누르면 그날 만난 친구들이 나와요.',
              note=''),
      ja=dict(name='さんぽにゃん', kind='さんぽの動物・植物図鑑', lead='路地の猫、道ばたの花、枝の上の鳥。パシャっと撮ると名前がわかり、自分だけのシール図鑑に貼られます。',
              say='今日のさんぽでは、だれに会ったにゃ',
              how='カメラで動物や植物を撮ると、AIが何かを見分け、主役だけを切り抜いたシールにして図鑑に貼ってくれます。路地の常連さん、翼のあるご近所さん、道ばたの小さな花など、9つの棚を埋めていきましょう。さんぽを始めると歩いた場所がドットの地球儀に塗られ、塗られたドットをタップするとその日に出会った友だちが見られます。',
              note='アプリは韓国語・英語・日本語に対応しています。'),
      en=dict(name='WalkNyang', kind='Walk-side nature album', lead='The cat around the corner, a flower by the road, a bird on a branch. Snap a photo to learn its name, then stick it into your own sticker album.',
              say='Who did you meet on your walk today, meow?',
              how='Photograph animals and plants and AI tells you what they are, then cuts out the star of the shot as a sticker for your album. Fill nine shelves, from Street Regulars to Winged Neighbors and Roadside Flowers. Start a walk and the places you pass light up on a dotted globe — tap a lit dot to see who you met that day.',
              note='The app is available in Korean, English and Japanese.')),

 # 출시하면: hidden을 지우고 store에 App Store 주소를 넣는다
 dict(slug='tockfilm', en_name='TockFilm', icon='assets/tockfilm.png', poster='#ffe9ad', hidden=True,
      store=[],
      shots={l: [f'assets/shots/tockfilm-{l}-{i}.webp' for i in range(1, 8)] for l in LANGS},
      promise={
        'ko': [('로그인 없이 바로 써요', '가입도 계정도 없어요. 열자마자 바로 찍어요.'), ('영상은 내 iPhone에만 저장돼요', '찍은 영상은 서버로 보내지 않아요. 완성한 영상은 사진 앱에 저장하거나 원하는 곳에 공유해요.'), ('모든 기능이 무료예요', '광고도 구독도 없어요. 마음에 들면 설정에서 후원할 수 있어요.')],
        'ja': [('ログインなしですぐ使えます', '会員登録もアカウントも不要です。開いたらすぐ撮れます。'), ('動画はiPhoneの中だけに保存されます', '撮った動画はサーバーに送りません。完成した動画は「写真」に保存したり、好きなところに共有したりできます。'), ('すべての機能が無料です', '広告もサブスクもありません。気に入ったら、設定から応援できます。')],
        'en': [('Use it without logging in', 'No sign-up, no account. Open it and start shooting.'), ('Your videos stay on your iPhone', 'Clips are never sent to a server. Save the finished film to Photos, or share it wherever you like.'), ('Every feature is free', 'No ads, no subscriptions. If you enjoy it, you can leave a tip in Settings.')],
      },
      free={'ko': '모든 기능 무료 · 광고 없음 · 로그인 필요 없음', 'ja': '全機能無料 · 広告なし · ログイン不要', 'en': 'Every feature free · No ads · No sign-in needed'},
      alts={'ko': ['하루 몇 초, 영상 일기. 촬영 화면', '모으면 하루 한 편. 조각을 이어 만든 영상의 편집 화면', '날짜를 손글씨로. 글씨체와 색, 크기를 고르는 화면', '쓱 그리면 내 스티커. 영상에 강아지와 커피잔 스티커를 붙인 화면', '대충 찍어도 예쁜 구도. 음식에 맞춘 안내선이 나온 촬영 화면', '영상은 내 iPhone에만. 하루하루의 장면이 쌓인 달력', '태엽 감듯 타이머. 레버를 감아 10초로 맞춘 촬영 화면'],
            'ja': ['1日数秒の動画日記。撮影画面', '集めれば一日が一本に。クリップをつないだ動画の編集画面', '日付を手書き文字で。文字の種類や色、大きさを選ぶ画面', '囲むだけでステッカーに。犬とコーヒーカップのステッカーを貼った画面', '線に合わせてきれいな構図。料理用のガイド線が出た撮影画面', '動画はiPhoneの中だけ。毎日の場面がたまったカレンダー', 'ぜんまい式のセルフタイマー。レバーを巻いて10秒に合わせた撮影画面'],
            'en': ['A few seconds. A video diary. The camera screen', 'Tiny clips, one daily film. The editing screen', 'Dates in handwriting. Choosing the lettering, color and size', 'Just circle it, it’s a sticker. Dog and coffee cup stickers on a video', 'Line up a lovely shot. The camera with a guide for food', 'Your videos stay on your iPhone. A calendar filled with daily scenes', 'Wind up the self-timer. The camera screen with the lever set to 10 seconds']},
      legal={'privacy': {'ko': '/tockfilm/privacy.html', 'ja': '/ja/tockfilm/privacy.html', 'en': '/en/tockfilm/privacy.html'}},
      faq={"ko": "<h3>무료로 쓸 수 있나요?</h3>\n<p>네, 모든 기능이 무료예요. 설정에 있는 후원은 선택이고, 후원해도 기능이 달라지지는 않아요.</p>\n<h3>찍은 영상은 어디에 저장되나요?</h3>\n<p>내 iPhone의 앱 안에 저장되고 서버로는 보내지 않아요. 앱을 지우면 앱 안의 영상도 함께 지워지니, 간직할 영상은 사진 앱에 저장해 주세요.</p>\n<h3>실수로 지운 영상을 되살릴 수 있나요?</h3>\n<p>네. 지난 기록 화면의 휴지통에서 30일 안에 되살릴 수 있어요.</p>\n<h3>동네 이름이나 걸음 수가 안 나와요</h3>\n<p>iPhone 설정 앱에서 TockFilm의 위치 권한과 동작 및 피트니스 권한이 켜져 있는지 확인해 주세요. 동네 이름은 인터넷에 연결되어 있어야 나오고, 걸음 수는 최근 7일까지만 넣을 수 있어요.</p>\n<h3>가로로도 찍을 수 있나요?</h3>\n<p>네. 세로로도 가로로도 찍을 수 있어요. 세로 영상과 가로 영상은 따로 만들어져요.</p>\n<h3>후원한 금액을 환불받고 싶어요</h3>\n<p>결제는 Apple이 처리해서 환불도 Apple에 요청해야 해요. <a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>에서 신청할 수 있어요.</p>\n<h3>문의는 어디로 하나요?</h3>\n<p><a href=\"mailto:sokurihj@gmail.com\">sokurihj@gmail.com</a>으로 메일을 보내 주세요. iPhone 기종과 iOS 버전을 함께 적어 주시면 더 빨리 확인할 수 있어요.</p>",
           "ja": "<h3>無料で使えますか？</h3>\n<p>はい、すべての機能を無料で使えます。設定にある応援は任意で、機能が変わることはありません。</p>\n<h3>撮った動画はどこに保存されますか？</h3>\n<p>iPhoneのアプリの中に保存され、サーバーには送りません。アプリを削除するとアプリの中の動画も消えるため、残したい動画は「写真」に保存してください。</p>\n<h3>間違えて消した動画は元に戻せますか？</h3>\n<p>はい。過去の記録の画面にあるゴミ箱から、30日以内なら元に戻せます。</p>\n<h3>場所の名前や歩数が出ません</h3>\n<p>iPhoneの「設定」アプリで、TockFilmの位置情報と「モーションとフィットネス」の許可がオンになっているかご確認ください。場所の名前にはインターネット接続が必要で、歩数を入れられるのは直近7日分までです。</p>\n<h3>横向きでも撮れますか？</h3>\n<p>はい。縦向きでも横向きでも撮れます。縦の動画と横の動画は別々に作られます。</p>\n<h3>応援した金額を返金してほしい</h3>\n<p>決済はAppleが行うため、返金もAppleにご請求ください。<a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>から申請できます。</p>\n<h3>お問い合わせ先はどこですか？</h3>\n<p><a href=\"mailto:sokurihj@gmail.com\">sokurihj@gmail.com</a>までメールをお送りください。iPhoneの機種とiOSのバージョンを添えていただくと、より早く確認できます。</p>",
           "en": "<h3>Is it free?</h3>\n<p>Yes, every feature is free. Tips in Settings are optional and don’t unlock anything.</p>\n<h3>Where are my videos stored?</h3>\n<p>Inside the app on your iPhone. They’re never sent to a server. Deleting the app also deletes the videos inside it, so save the ones you want to keep to Photos.</p>\n<h3>Can I get back a clip I deleted by mistake?</h3>\n<p>Yes. You can restore it within 30 days from the trash on the past days screen.</p>\n<h3>The place name or step count isn’t showing</h3>\n<p>In the iPhone Settings app, check that Location and Motion &amp; Fitness are turned on for TockFilm. Place names need an internet connection, and steps are available only for the last 7 days.</p>\n<h3>Can I shoot in landscape?</h3>\n<p>Yes. You can shoot tall or wide. Tall clips and wide clips are made into separate videos.</p>\n<h3>How do I get a refund for a tip?</h3>\n<p>Apple processes all payments, so refunds are requested from Apple at <a href=\"https://reportaproblem.apple.com\">reportaproblem.apple.com</a>.</p>\n<h3>How do I contact you?</h3>\n<p>Email <a href=\"mailto:sokurihj@gmail.com\">sokurihj@gmail.com</a>. Including your iPhone model and iOS version helps us look into it faster.</p>"},
      meta={'released': '', 'platform': 'iOS', 'price': {'ko': '무료 · 후원은 선택', 'ja': '無料 · 応援は任意', 'en': 'Free · optional tips'}},
      pills=['iPhone · iOS 17+', '한국어 · English · 日本語'],
      ko=dict(name='TockFilm', kind='브이로그 카메라', lead='하루에 몇 초씩만 톡 찍어요. 짧은 조각이 모이면 하루가 영상 한 편이 돼요.',
              say='오늘은 어떤 순간을 남길 거냥',
              how='0.5초부터 10초까지 원하는 길이로 찍으면, 조각을 이어 하루를 영상 한 편으로 만들어요. 찍은 날짜와 시간, 동네 이름, 걸음 수, 짧은 메모를 손글씨로 얹고 글씨체와 색, 크기, 자리도 바꿔요. 영상이나 사진 속 물건에 동그라미를 그리면 스티커가 돼요. 음식, 소품, 인물, 풍경에 맞는 안내선이 구도를 도와주고, 안내선은 영상에 남지 않아요. 지난 하루는 달력에서 열어 다시 영상으로 만들 수 있어요.',
              note=''),
      ja=dict(name='TockFilm', kind='Vlogカメラ', lead='一日に数秒ずつ、トックと撮るだけ。短いクリップを集めると、一日が一本の動画になります。',
              say='今日はどんな瞬間を残すにゃ',
              how='0.5秒から10秒まで好きな長さで撮ると、クリップをつないで一日を一本の動画にします。撮った日付と時刻、場所の名前、歩数、短いメモを手書き文字で入れられ、文字の種類や色、大きさ、位置も変えられます。動画や写真の中のものを丸で囲むと、ステッカーになります。料理、小物、人物、風景に合わせたガイド線が構図を助け、ガイド線は動画には残りません。過去の日はカレンダーから開いて、もう一度動画にできます。',
              note='アプリは韓国語・英語・日本語に対応しています。'),
      en=dict(name='TockFilm', kind='Vlog camera', lead='Shoot just a few seconds at a time. Tiny clips add up to one little film of your day.',
              say='Which moment will you keep today, meow?',
              how='Pick a clip length from 0.5 to 10 seconds, and TockFilm joins your clips into one film of your day. Add the date and time, the place, your steps or a short note in handwriting, and change the lettering, color, size and position. Circle something in a video or photo to turn it into a sticker. On-screen guides for food, small items, people and views help you frame the shot, and they never appear in your video. Open any past day from the calendar and make its video again.',
              note='The app is available in Korean, English and Japanese.')),
]

SITE = 'https://nyangnyangbit.com'
OG_LOCALE = {'ko': 'ko_KR', 'ja': 'ja_JP', 'en': 'en_US'}

def head(lang, title, desc, depth, path='', image=None, noindex=False):
    up = '../' * depth
    # 같은 페이지의 다른 언어판(hreflang)과 대표 주소(canonical) — 검색이 언어판을 한 묶음으로 보고, 공유 링크의 주소가 하나로 모인다
    url = f'{SITE}{PREFIX[lang]}{path}'
    alts = ''.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{PREFIX[l]}{path}">\n' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{SITE}/{path}">\n'
    # 카카오톡·인스타·X·스레드에 링크를 올릴 때 뜨는 카드. 첫 화면·소개·냥냥서가는 1200x630 이미지(assets/og), 앱 아이콘만 있으면 작은 카드.
    # twitter:image를 따로 두는 건 X가 og:image를 못 읽는 경우를 위해서다(둘 다 절대 주소)
    share = (f'<meta property="og:image" content="{SITE}/{image}">\n<meta name="twitter:image" content="{SITE}/{image}">\n<meta name="twitter:card" content="{"summary_large_image" if image.startswith("assets/og/") else "summary"}">\n' if image else '<meta name="twitter:card" content="summary">\n')
    share += ('<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n' if image and image.startswith('assets/og/') else '')
    hand = {'ko': 'Gowun+Batang:wght@700', 'ja': 'Zen+Old+Mincho:wght@700', 'en': 'Gowun+Batang:wght@700'}[lang]
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
{'<meta name="robots" content="noindex">\n' if noindex else ''}<link rel="canonical" href="{url}">
{alts}<meta property="og:type" content="website">
<meta property="og:site_name" content="{UI[lang]['studio']}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{OG_LOCALE[lang]}">
{share}<link rel="icon" type="image/png" href="/assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family={hand}&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/style.css?v={ver('style.css')}">
<script src="/theme.js?v={ver('theme.js')}"></script>
</head>
<body>
"""

def header(lang, path):
    u = UI[lang]; p = PREFIX[lang]
    langs = ''.join(f'<a class="lang" href="{PREFIX[l]}{path}"{" aria-current=\"page\"" if l == lang else ""}>{l.upper()}</a>' for l in LANGS)
    return f"""<header class="nav">
  <a class="brand" href="{p}"><img src="/assets/cat.png" alt="" width="28" height="28"><b>{UI['en']['studio']}</b></a>
  <nav><a href="{p}#apps">{u['apps']}</a><a href="{p}about/">{u['about']}</a><span class="langs">{langs}</span></nav>
</header>
"""

def cards(lang, current=None, small=False):
    """앱 폴라로이드 — 첫 화면과 앱 페이지 아래 "다른 앱"에 같이 쓴다. 고양이가 고른 카드 윗변 뒤에서 빼꼼한다(main.js)."""
    p = PREFIX[lang]; out = []
    for i, a in enumerate(APPS):
        t = a[lang]
        if a['slug'] == current or a.get('hidden'): continue
        out.append(f"""    <a class="card" href="{p}{a['slug']}/" style="--rot:{('-2deg', '1.6deg', '-1deg')[i % 3]}; --poster:{a['poster']}">
      <span class="tape"></span>
      <span class="win"><img src="/{a['icon']}" alt="" width="200" height="200"></span>
      <span class="lab"><b>{escape(t['name'])}</b>{escape(t['kind'])}{' · ' + UI[lang]['soon'] if a.get('teaser') else ''}</span>
    </a>""")
    n, k = UI[lang]['next_app']
    out.append(f"""    <span class="card soon" style="--rot:1.2deg; --poster:#f3f1ec"><span class="tape"></span><span class="win"><span class="q">?</span></span><span class="lab"><b>{n}</b>{k}</span></span>""")
    return f'<div class="cards{" small" if small else ""}">\n' + '\n'.join(out) + '\n<img class="sitter" src="/assets/cat.png" alt=""></div>'

def footer(lang):
    return f"""<footer class="foot"><span>© 2026 NyangBit</span><a href="mailto:{EMAIL}">{EMAIL}</a></footer>
<script src="/main.js?v={ver('main.js')}"></script>
</body>
</html>
"""

def pick(v, lang):
    return v[lang] if isinstance(v, dict) else v

def write(path, html):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    open(path, 'w').write(html)
    print('wrote', path)

for lang in LANGS:
    u = UI[lang]; base = '' if lang == 'ko' else f'{lang}/'
    # ── 첫 화면 ──
    write(f'{base}index.html', head(lang, f"{u['studio']} — {u['home_h'].replace('<br>', ' ')}", u['home_p'], 0, image=f'assets/og/studio-{lang}.png') + header(lang, '') + f"""<main class="home">
  <h1 class="hero">{u['home_h']}</h1>
  <p class="hero-p">{u['home_p']}</p>
  <section id="apps" aria-label="{u['apps']}">
{cards(lang)}
  </section>
</main>
""" + footer(lang))

    # ── 앱 페이지 ──
    for a in APPS:
        t = a[lang]; m = a['meta']
        shots = a['shots'][lang] if isinstance(a['shots'], dict) else a['shots']
        store = ''.join(f'<a class="btn" href="{h.replace('{cc}', STORE_CC[lang]).replace('{hl}', lang)}">{escape(n)}</a>' for n, h in a['store']) or f'<span class="pill">App Store · {u["soon"]}</span>'
        store += ''.join(f'<span class="pill">{escape(n)} · {u["soon"]}</span>' for n in a.get('soon_store', []))
        legal = ''.join(f'<a href="{pick(h, lang)}">{u[k]}</a>' for k, h in a['legal'].items())
        faq = ''
        if 'faq' in a:
            # 질문(h3)+답(p) 쌍을 눌러서 여는 접이식으로 바꾼다. 본문은 그대로 두고 감싸기만 한다
            qa = re.sub(r'<h3>(.*?)</h3>\n<p>(.*?)</p>', r'<details><summary>\1</summary><p>\2</p></details>', a['faq'][lang], flags=re.S)
            faq = f'<section class="faq"><h2>{u["faq"]}</h2>\n' + qa + '\n</section>'
        # 출시 전 앱(store가 비어 있음)은 누를 곳이 없으니 하단 바를 만들지 않는다
        cta_bar = f'<div class="cta-bar away" aria-label="{u["get"]}">{store}</div>' if a['store'] else ''
        alts = a.get('alts', {}).get(lang, [])
        # 스크린샷을 본 사람이 설치를 망설이는 자리에 믿을 근거 세 가지를 글만으로 보여 준다(카드·아이콘 없음). 출시 전 앱은 약속할 게 없어 만들지 않는다
        promise = ''
        # 숨김 앱은 출시 때 모습 그대로 미리 만들어 두는 페이지라 보여 준다
        if a.get('promise') and (a['store'] or a.get('hidden')):
            promise = '<ul class="promise">' + ''.join(f'<li><b>{escape(h)}</b><span>{escape(d)}</span></li>' for h, d in a['promise'][lang]) + '</ul>'
        free_line = f'<p class="free">{escape(a["free"][lang])}</p>' if a.get('free') and a['store'] else ''
        # 스크린샷 띠 아래의 이전/다음 + 현재 위치(main.js가 움직인다). 출시 전 앱처럼 띠가 비면 만들지 않는다
        chev = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>'
        shots_nav = '' if a.get('teaser') or not shots else f'<div class="shots-nav"><button type="button" class="prev" aria-label="{u["prev"]}" disabled>{chev("M15 5l-7 7 7 7")}</button><span class="count" aria-live="polite">1 / {len(shots)}</span><button type="button" class="next" aria-label="{u["next"]}">{chev("M9 5l7 7-7 7")}</button></div>'
        note = f'<p class="note">{escape(t["note"])}</p>' if t['note'] else ''
        write(f'{base}{a["slug"]}/index.html', head(lang, f"{t['name']} — {t['kind']} · {u['studio']}", t['lead'], 1, f"{a['slug']}/", a.get('og', a['icon']).format(lang=lang), noindex=a.get('hidden')) + header(lang, f"{a['slug']}/") + f"""<main class="proj" style="--poster:{a['poster']}">
  <aside class="side">
    <div class="head">
    <div class="titlebar"><img class="app-icon" src="/{a['icon']}" alt="" width="64" height="64"><h1 class="title"{f' style="font-size:{t["title_size"]}"' if t.get('title_size') else ''}>{escape(t['name'])}</h1></div>
    <p class="kind">{escape(t['kind'])}</p>
    <p class="lead">{escape(t['lead'])}</p>
    {note}
    <div class="cta">{store}</div>
    {free_line}
    </div>
    <div class="more">
    <p class="say"><img src="/assets/cat.png" alt="" width="40" height="40"><span>{escape(t['say'])}</span></p>
    {'' if a.get('teaser') else f"<h2>{u['how']}</h2>\n    <p>{escape(t['how'])}</p>"}
    <h2>{u['platforms']}</h2>
    <div class="pills">{''.join(f'<span class="pill">{escape(x)}</span>' for x in a['pills'] + [pick(m['released'], lang), pick(m['price'], lang)] if x)}</div>
    <p class="legal">{legal}<a href="mailto:{EMAIL}">{u['contact']}</a></p>
    </div>
  </aside>
  <div class="main">
    <div class="shots">{'' if a.get('teaser') else ''.join(f'<figure class="shot{" wide" if "-mac-" in s else ""}" style="--rot:{("-1.5deg", "1.2deg", "-0.8deg", "1.6deg", "-1.2deg")[i % 5]}"><span class="tape"></span><img src="/{s}" alt="{escape(alts[i] if i < len(alts) else t["name"])}" loading="lazy"></figure>' for i, s in enumerate(shots))}</div>
    {shots_nav}
    {promise}
    {faq}
    <section class="others" aria-label="{u['others']}"><h2>{u['others']}</h2>
{cards(lang, a['slug'], small=True)}
    </section>
  </div>
</main>
{cta_bar}
""" + footer(lang))

    # ── 소개: 왼쪽에 연락처·앱 목록, 오른쪽에 큰 한마디·만드는 방식·앱 폴라로이드 ──
    sns = ''.join(f'<a href="{h}">{n}</a>' for n, h in SNS if h)
    sns = f'<h2>{u["sns_h"]}</h2><p class="links">{sns}</p>' if sns else ''
    app_pills = ''.join(f'<a class="pill" href="{PREFIX[lang]}{a["slug"]}/">{escape(a[lang]["name"])}</a>' for a in APPS if not a.get('hidden'))
    privacy = ''.join(f'<a href="{pick(a["legal"]["privacy"], lang)}">{escape(a[lang]["name"])}</a>' for a in APPS if 'privacy' in a['legal'] and not a.get('hidden'))
    ways = ''.join(f'<li><b>{escape(h)}</b><p>{escape(t)}</p></li>' for h, t in u['ways'])
    write(f'{base}about/index.html', head(lang, f"{u['about_h']} · {u['studio']}", u['about_p'][0], 1, 'about/', f'assets/og/studio-{lang}.png') + header(lang, 'about/') + f"""<main class="proj about">
  <aside class="side">
    <h1 class="title">{u['studio']}</h1>
    <p class="kind">{u['about_kind']}</p>
    <p class="say"><img src="/assets/cat.png" alt="" width="40" height="40"><span>{escape(u['about_say'])}</span></p>
    <h2>{u['contact']}</h2>
    <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
    {sns}
    <h2>{u['apps']}</h2>
    <div class="pills">{app_pills}</div>
    <h2>{u['privacy']}</h2>
    <p class="legal">{privacy}</p>
  </aside>
  <div class="main">
    <p class="big">{u['about_big']}</p>
    {''.join(f'<p class="intro">{escape(x)}</p>' for x in u['about_p'])}
    <ol class="ways">{ways}</ol>
    <section aria-label="{u['made']}"><h2 class="sub">{u['made']}</h2>
{cards(lang)}
    </section>
  </div>
</main>
""" + footer(lang))
