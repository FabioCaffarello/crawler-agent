from deepdiff import DeepDiff


class DomDiffEngine:
    @staticmethod
    def compute_diff(pre_html, post_html):
        return DeepDiff(pre_html, post_html, ignore_order=True)
