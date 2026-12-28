#!/bin/sh
# Verify a read-only postfiatd checkout against pinned commit 0085a1ff885d6a446369cf73a4430f75af22be55
# by file digest and anchor line. Reads text only; executes no upstream code.
set -u
UP="${1:?usage: verify-upstream-pin.sh /path/to/postfiatd-checkout}"
fail=0
check_file() {
  got=$(sha256sum "$UP/$1" 2>/dev/null | cut -d' ' -f1)
  if [ "$got" = "$2" ]; then echo "PASS file $1"; else echo "FAIL file $1 got=$got"; fail=1; fi
}
check_anchor() {
  line=$(sed -n "${2}p" "$UP/$1" 2>/dev/null)
  case "$line" in *"$3"*) echo "PASS anchor $1:$2";; *) echo "FAIL anchor $1:$2: $line"; fail=1;; esac
}
check_file "include/xrpl/protocol/Book.h" "2b0348e0829ebedf53aef09a342cea81a75ff59fbb5a37a929660a27cbac1fab"
check_file "include/xrpl/protocol/Quality.h" "32acfedb2a2c43a349bc16ed72af0a16959e6923e1bef048b95a2f54f012e0f9"
check_file "src/libxrpl/protocol/Quality.cpp" "7a1a74f08445d9e6f0f7d127630e41fb5547b341139852e0a216992196e14d47"
check_file "src/libxrpl/protocol/Indexes.cpp" "d47d6908a488111b3fc0009ebfa5d11cec958526b76141b2866b9c35f3b4f8cf"
check_file "src/xrpld/app/tx/detail/BookTip.h" "5792a3bfc93826e0872ebad523e27773206af576b280cc03de152742af558ba3"
check_file "src/xrpld/app/tx/detail/BookTip.cpp" "ccd8f935f9d58a4e387a9ed40f76febbb516868e6fed68f84c471ab5b8f0755c"
check_file "src/xrpld/app/tx/detail/OfferStream.h" "626ca264bdca73d1de48d2230fe510fb8894d3ad714be0db3a777b04192b2fbc"
check_file "src/xrpld/app/tx/detail/OfferStream.cpp" "dcc07742c5b80eaca9df6bb5d44c76c22073d48f3375136b948f05d1a676145d"
check_file "src/xrpld/app/paths/detail/BookStep.cpp" "2e5b771325224054485734efc0574d6b84614469c39358d07557a27e49df82c2"
check_file "src/xrpld/app/tx/detail/CreateOffer.cpp" "e5945e91b77885d60164c07a1055cdadd5e928aeebea4d6d6b0c02848c61c3e1"
check_anchor "include/xrpl/protocol/Book.h" 35 "class Book final"
check_anchor "include/xrpl/protocol/Book.h" 75 "reversed(Book const& book);"
check_anchor "include/xrpl/protocol/Quality.h" 106 "as the inverse of the ratio"
check_anchor "include/xrpl/protocol/Quality.h" 254 "operator<(Quality const& lhs"
check_anchor "src/libxrpl/protocol/Quality.cpp" 101 "Quality::ceil_in(Amounts const& amount"
check_anchor "src/libxrpl/protocol/Quality.cpp" 158 "composed_quality(Quality const& lhs"
check_anchor "src/libxrpl/protocol/Indexes.cpp" 117 "getBookBase(Book const& book)"
check_anchor "src/xrpld/app/tx/detail/BookTip.h" 32 "Offers are presented from highest quality"
check_anchor "src/xrpld/app/tx/detail/BookTip.cpp" 61 "m_quality = Quality(getQuality(*first_page));"
check_anchor "src/xrpld/app/tx/detail/OfferStream.h" 104 "Offers are always presented in decreasing quality."
check_anchor "src/xrpld/app/tx/detail/OfferStream.cpp" 256 "// Remove if expired"
check_anchor "src/xrpld/app/paths/detail/BookStep.cpp" 406 "limitSelfCrossQuality("
check_anchor "src/xrpld/app/paths/detail/BookStep.cpp" 464 "checkQualityThreshold(Quality const& quality) const"
check_anchor "src/xrpld/app/tx/detail/CreateOffer.cpp" 364 "Quality threshold{takerAmount.out, sendMax};"
check_anchor "src/xrpld/app/tx/detail/CreateOffer.cpp" 378 "additional path with XRP as the intermediate"
check_anchor "src/xrpld/app/tx/detail/CreateOffer.cpp" 417 "partial payment"
if [ "$fail" -eq 0 ]; then echo "PIN VERIFICATION PASSED"; else echo "PIN VERIFICATION FAILED"; fi
exit "$fail"
