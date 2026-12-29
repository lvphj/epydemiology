import pandas as pd
import epydemiology as epy


def test_duplicate_index_separate_groups_false_issue_53():
    """Regression test for GitHub issue #53 with phjSeparateRegexGroups=False."""
    base_values = ["abc_def", "ghi_jkl", "mno_pqr", "stu_vwx", "yza_bcd", "efg_hij"]
    regex = "^(?P<pt1>.{3})_(?P<pt2>.{3}$)"

    sequential_df = pd.DataFrame({"name": base_values}, index=[0, 1, 2, 3, 4, 5])
    expected = epy.phjFindRegexNamedGroups(
        phjDF=sequential_df,
        phjDescriptorVarName="name",
        phjNamedGroupRegexStr=regex,
        phjSeparateRegexGroups=False,
        phjNumberMatchesVarName="numberMatches",
        phjMatchedGroupVarName="matchedGroup",
        phjUnclassifiedStr="unclassified",
        phjMultipleMatchStr="multiple",
        phjCleanup=False,
        phjPrintResults=False,
    )

    dup_index = [0, 0, 1, 1, 2, 2]
    duplicate_df = pd.DataFrame({"name": base_values}, index=dup_index)
    result = epy.phjFindRegexNamedGroups(
        phjDF=duplicate_df,
        phjDescriptorVarName="name",
        phjNamedGroupRegexStr=regex,
        phjSeparateRegexGroups=False,
        phjNumberMatchesVarName="numberMatches",
        phjMatchedGroupVarName="matchedGroup",
        phjUnclassifiedStr="unclassified",
        phjMultipleMatchStr="multiple",
        phjCleanup=False,
        phjPrintResults=False,
    )

    # Input DataFrame must not be mutated in place
    assert list(duplicate_df.columns) == ["name"]
    assert list(duplicate_df.index) == dup_index

    # Output must keep 1-to-1 row alignment (6 rows, not 24) and preserve duplicate index
    assert result.shape == (6, 5)
    assert list(result.index) == dup_index
    pd.testing.assert_frame_equal(
        result.reset_index(drop=True),
        expected.reset_index(drop=True),
    )


def test_duplicate_index_separate_groups_true():
    """Verify duplicate string indices also align 1-to-1 when phjSeparateRegexGroups=True."""
    df = pd.DataFrame(
        {"desc": ["cat dog", "cat bird", "fish", "dog elephant"]},
        index=["grpA", "grpA", "grpB", "grpB"],
    )
    regex = r"(?P<feline>cat)|(?P<canine>dog)"

    result = epy.phjFindRegexNamedGroups(
        phjDF=df,
        phjDescriptorVarName="desc",
        phjNamedGroupRegexStr=regex,
        phjSeparateRegexGroups=True,
        phjNumberMatchesVarName="nMatches",
        phjMatchedGroupVarName="group",
        phjUnclassifiedStr="none",
        phjMultipleMatchStr="both",
        phjCleanup=False,
        phjPrintResults=False,
    )

    assert result.shape == (4, 5)
    assert list(result.index) == ["grpA", "grpA", "grpB", "grpB"]
    assert list(result["desc"]) == ["cat dog", "cat bird", "fish", "dog elephant"]
    assert list(result["nMatches"]) == [2, 1, 0, 1]
    assert list(result["group"]) == ["both", "feline", "none", "canine"]


def test_duplicate_multiindex_and_cleanup():
    """Verify duplicate MultiIndex and phjCleanup=True preserve index and drop group columns."""
    multi_idx = pd.MultiIndex.from_tuples(
        [("clinic1", 1), ("clinic1", 1), ("clinic2", 2)],
        names=["clinic", "visit"],
    )
    df = pd.DataFrame(
        {"code": ["A_100", "B_200", "invalid"]},
        index=multi_idx,
    )
    regex = r"^(?P<prefix>[AB])_(?P<num>\d+)$"

    result = epy.phjFindRegexNamedGroups(
        phjDF=df,
        phjDescriptorVarName="code",
        phjNamedGroupRegexStr=regex,
        phjSeparateRegexGroups=False,
        phjNumberMatchesVarName="matches",
        phjMatchedGroupVarName="matched",
        phjUnclassifiedStr="unclassified",
        phjMultipleMatchStr="multiple",
        phjCleanup=True,
        phjPrintResults=False,
    )

    assert result.shape == (3, 3)
    pd.testing.assert_index_equal(result.index, multi_idx)
    assert list(result.columns) == ["code", "matches", "matched"]
    assert list(result["matches"]) == [2, 2, 0]
    assert list(result["matched"]) == ["multiple", "multiple", "unclassified"]
