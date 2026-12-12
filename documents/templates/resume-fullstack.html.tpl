    <section class="doc-section">
      <h2>CLOV · 모임 일정 공유 서비스 <span class="doc-period">$clov_period</span></h2>
      <article class="doc-entry">
        <div class="doc-entry-head"><h3>방마다 초대 코드 한 건만 유지</h3></div>
        <p class="doc-body">4인 팀을 이끌며 초대 코드 발급 API와 입장 화면을 맡았습니다. Claude Code를 활용해 구현하고 변경 사항을 검토한 뒤 병합했습니다.</p>
        <p class="doc-body">초대 코드를 다시 발급할 때마다 MySQL에 이전 코드가 쌓였습니다. 방 ID에 고유 제약을 걸고, 재발급할 때는 기존 행을 갱신하도록 SQL을 바꿨습니다.</p>
        <p class="doc-summary">통합 테스트에서 코드를 재발급해도 방당 한 행만 남았고, 같은 코드로 신청한 두 사람의 가입 요청은 각각 접수됐습니다.</p>
        <p class="doc-links">
          <a href="https://github.com/Pickeslog/clov-api/pull/55">초대 API와 DB 변경</a>
          <a href="https://github.com/Pickeslog/clov-api/blob/51665b8a8457de0608424923e5c08e9a02d97ee4/src/test/java/com/korit/clovapi/domain/invite/InviteIntegrationTest.java#L215-L248">재발급·가입 신청 테스트</a>
        </p>
      </article>

      <article class="doc-entry">
        <div class="doc-entry-head"><h3>첫 화면에서 초대 코드로 입장하기</h3></div>
        <p class="doc-body">동기가 초대 코드를 어디에 입력할지 한참 찾았다고 했습니다. 방이 없는 계정으로 확인하니 첫 화면은 ‘방 만들기’만 안내하고 있었습니다. ‘초대 코드로 입장’ 버튼을 추가하고 빈 방 목록에서 정렬과 편집 버튼을 숨겼습니다.</p>
        <p class="doc-body">너비 375px의 모바일 화면에서 버튼을 누르면 코드 입력창이 열리는지 확인했습니다. 이미 방이 있는 계정에서는 즐겨찾기가 비어 있어도 신규 사용자 안내가 뜨지 않았습니다.</p>
        <p class="doc-links"><a href="https://github.com/Pickeslog/clov-web/pull/344">React 화면 변경과 계정별 확인 결과</a></p>
      </article>

      <article class="doc-entry">
        <div class="doc-entry-head"><h3>로그인 페이지 직접 접속 시 404 해결</h3></div>
        <p class="doc-body">로그인 주소를 직접 열어도 React 화면을 불러오도록 Nginx의 <code>try_files</code> 규칙을 고쳤습니다. Docker 이미지를 다시 빌드해 확인하니 <code>/login</code>은 404에서 200으로 바뀌었고, 없는 정적 파일은 여전히 404를 반환했습니다.</p>
        <p class="doc-links"><a href="https://github.com/Pickeslog/clov-web/pull/161">Nginx 설정 변경과 경로별 응답</a></p>
      </article>
    </section>

    <section class="doc-section">
      <h2>NetProof · API 오류와 지연 처리 <span class="doc-period">$netproof_period</span></h2>
      <p class="doc-body">네트워크 설정을 바꾸면 목표한 통신이 가능한지, 다른 통신에는 어떤 영향이 있는지 각각 보여 주는 시뮬레이션입니다. 실습 목표와 변경 범위는 제가 정하고, 구현은 Codex에 맡겼습니다.</p>
      <p class="doc-body">병합 전에 코드와 시험 기록을 대조했습니다. 한쪽 API가 실패해도 다른 결과는 남았고, 입력을 바꾼 뒤 늦게 도착한 이전 응답은 화면에 표시되지 않았습니다.</p>
      <p class="doc-links">
        <a href="https://github.com/myeongjundev/netproof/pull/54">API 연동과 오류 처리 검증</a>
        <a href="https://netproof-vert.vercel.app/#/fix/fix-01">시뮬레이션 열기</a>
      </p>
    </section>

    <section class="doc-section">
      <h2>해담시청 · 포털 차단과 복구 확인 <span class="doc-period">$haedam_soar_period</span></h2>
      <p class="doc-body">팀에서는 Codex를 활용해 초기 React·Flask 포털 구현에 참여하고 통합 시험을 조율했습니다.</p>
      <p class="doc-body">별도로 구성한 개인 랩에서는 차단 대상의 요청만 시간 초과로 끝났고, 정상 사용자는 HTTP 200을 받았습니다. 운영자 승인 후 차단을 풀자 양쪽 모두 HTTP 200을 받았습니다.</p>
      <p class="doc-links">
        <a href="https://github.com/NoBugs-Aleph/aleph-soar-public/blob/adc1ba96aadd63c99e9f672a367baff28f0a0bcc/docs/member-contribution.md">팀에서 맡은 역할</a>
        <a href="https://github.com/myeongjundev/haedam-soar-portfolio/blob/91806511c09af2d23d6a5dd56f1ef8b43c0c371e/docs/s10-results-20261110.md">개인 랩에서 확인한 결과</a>
      </p>
    </section>
