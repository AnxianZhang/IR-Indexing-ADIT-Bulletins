# Good practices
- One line, one sentence
- No blanc space for structuration, always use latex commands
- Always use the combination of `\label` and `\ref`, please see : [latext image](#image)

# How to use latex
### Document organisation
##### Structure
```latex
\chapter{Chapter title}
\section{Section title}
\subsection{Sub sectoin title}
```

##### Separate files
```latex
% \include skip a page
\include{parts/introduction}
\include{parts/method}
\include{parts/conclusion}

% \input add to the following
\input{parts/introduction}
```

### Text formatting
##### Bold
```latex
\textbf{text}
```

##### Italic
```latex
\textit{text}
```

##### Code
``` latex
\texttt{texte}
```

### Lists
#### Bullet point
```latex
\begin{itemize}
\item item 1
\item item 2
\end{itemize}
```

#### Numbered point
```latex
\begin{enumerate}
\item step 1
\item step 2
\end{enumerate}
```

### Image
#### Insert image
```latex
\begin{figure}[ht]
    \centering
    \includegraphics{assets/UTC.eps}
    \caption{this is the description of the figure}
    
    % label is used to reference the img in another location    
    \label{fig:label-figure}
\end{figure}

```

#### Referencing
```latex
\ref{fig:label-figure} show that \ldots
```

### Table
```latex
\begin{tabular}{|c|c|}
    \hline
    Nom   & Age \\
    \hline
    Alice & 20  \\
    Bob   & 22  \\
    \hline
\end{tabular}
```

### Glossary
#### Definition
All definitions are in [glossary.sty](lib%2Fglossary.sty) file.
```latex
\newglossaryentry{word}{
    name=word,
    description={word details}
}
```

#### Reference
```latex
\gls{word}
```