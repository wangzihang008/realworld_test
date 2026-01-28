import React, { useState, useEffect, useRef } from 'react';
import { User, Scroll, Zap, Heart, Sword, Wind, Star, Sparkles, HelpCircle } from 'lucide-react';

const ThreeKingdomsGame = () => {
  const [gameState, setGameState] = useState('setup'); // setup, playing, ended
  const [character, setCharacter] = useState(null);
  const [storyExpectations, setStoryExpectations] = useState({
    thrilling: 50,
    brainy: 50,
    tearful: 50
  });
  const [actionPoints, setActionPoints] = useState(5);
  const [adviceCount, setAdviceCount] = useState(0);
  const [turnNumber, setTurnNumber] = useState(1);
  const [storyContent, setStoryContent] = useState('');
  const [playerInput, setPlayerInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [conversationHistory, setConversationHistory] = useState([]);
  const storyRef = useRef(null);

  const availableCharacters = [
    {
      id: 'liu_bei',
      name: '刘备',
      title: '仁德之主',
      health: 80,
      will: 90,
      strength: 60,
      agility: 50,
      fate: 75,
      lifespan: 100,
      traits: ['仁德', '笼络人心'],
      mainQuest: '在赤壁之战中联合孙权击败曹操',
      sideQuest: '说服诸葛亮出山相助'
    },
    {
      id: 'cao_cao',
      name: '曹操',
      title: '乱世枭雄',
      health: 85,
      will: 95,
      strength: 75,
      agility: 65,
      fate: 70,
      lifespan: 100,
      traits: ['多疑', '用兵如神'],
      mainQuest: '在赤壁之战中统一南方',
      sideQuest: '稳固北方根基，招揽谋士'
    },
    {
      id: 'zhuge_liang',
      name: '诸葛亮',
      title: '卧龙先生',
      health: 60,
      will: 100,
      strength: 40,
      agility: 55,
      fate: 90,
      lifespan: 100,
      traits: ['智谋超群', '忠诚不二'],
      mainQuest: '辅佐刘备三分天下',
      sideQuest: '在隆中对策中展现天下大势'
    }
  ];

  const startGame = async (selectedChar) => {
    setCharacter(selectedChar);
    setGameState('playing');
    setStoryContent('');
    setConversationHistory([]);
    
    const initialPrompt = `你是一位擅长讲述三国故事的AI主持人。现在开始一场基于三国时期赤壁之战的视觉小说解谜游戏。

玩家扮演角色：${selectedChar.name}（${selectedChar.title}）
主线任务：${selectedChar.mainQuest}
支线任务：${selectedChar.sideQuest}

故事期待设定：
- 惊险程度：${storyExpectations.thrilling}/100
- 烧脑程度：${storyExpectations.brainy}/100
- 催泪程度：${storyExpectations.tearful}/100

角色属性：
- 血量：${selectedChar.health}
- 意志：${selectedChar.will}
- 力量：${selectedChar.strength}
- 敏捷：${selectedChar.agility}
- 命运：${selectedChar.fate}
- 先天特性：${selectedChar.traits.join('、')}

**重要规则**：
1. 你需要根据玩家的行动，判断这是"大行动"、"中行动"还是"小行动"：
   - 大行动（5点）：对主线剧情影响重大、难度极高、需要综合多项能力的行动
   - 中行动（2点）：有一定难度和影响、需要特定能力的行动
   - 小行动（1点）：简单、影响较小的日常行动
   
2. 判断标准包括：
   - 玩家的六维能力（${selectedChar.strength}力量，${selectedChar.agility}敏捷，${selectedChar.will}意志等）
   - 行动施予对象的能力
   - 现实难度
   - 对主线剧情的影响程度

3. 当玩家请求建议时（使用"建议"或"帮助"等关键词），提供3个可能的行动建议。否则不要主动给出选项。

请用第一人称视角，以${selectedChar.name}的身份，开启这场赤壁之战的故事。描述当前的场景、氛围。不要给出行动选项，让玩家自由行动。

请用生动的中文讲述，字数控制在250字左右。`;

    await callClaudeAPI(initialPrompt, true);
  };

  const callClaudeAPI = async (userMessage, isSystemInit = false) => {
    setIsLoading(true);

    try {
      const messages = isSystemInit ? 
        [{ role: 'user', content: userMessage }] :
        [...conversationHistory, { role: 'user', content: userMessage }];

      const response = await fetch('https://api.anthropic.com/v1/messages', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          model: 'claude-sonnet-4-20250514',
          max_tokens: 1500,
          messages: messages
        })
      });

      const data = await response.json();
      const aiResponse = data.content
        .filter(item => item.type === 'text')
        .map(item => item.text)
        .join('\n');

      // 更新对话历史
      setConversationHistory([
        ...messages,
        { role: 'assistant', content: aiResponse }
      ]);

      // 追加到故事内容
      if (isSystemInit) {
        setStoryContent(`【AI主持人】\n${aiResponse}\n\n`);
      } else {
        setStoryContent(prev => prev + `\n\n${aiResponse}\n\n`);
      }

      // 解析AI响应中的行动点消耗
      const actionMatch = aiResponse.match(/(?:大行动|中行动|小行动)/);
      if (actionMatch && !userMessage.includes('建议') && !userMessage.includes('帮助')) {
        const actionType = actionMatch[0];
        const pointCost = actionType === '大行动' ? 5 : actionType === '中行动' ? 2 : 1;
        setActionPoints(prev => Math.max(0, prev - pointCost));
      }

    } catch (error) {
      console.error('AI调用错误:', error);
      setStoryContent(prev => prev + '\n\n【系统】主持人暂时失去了声音...请稍后再试。\n\n');
    } finally {
      setIsLoading(false);
    }
  };

  const handlePlayerAction = async () => {
    if (!playerInput.trim()) {
      alert('请输入你的行动或想法！');
      return;
    }

    const isAskingAdvice = playerInput.includes('建议') || playerInput.includes('帮助') || 
                          playerInput.includes('提示') || playerInput.includes('怎么');

    // 如果是请求建议
    if (isAskingAdvice) {
      if (adviceCount >= 3) {
        alert('本回合已使用完3次建议机会！');
        return;
      }
      
      // 请求建议会扣除1点行动点
      if (actionPoints < 1) {
        alert('行动点数不足，无法请求建议！');
        return;
      }

      setAdviceCount(prev => prev + 1);
      setActionPoints(prev => prev - 1);
      
      const advicePrompt = `玩家请求建议（第${adviceCount + 1}次，本回合剩余${2 - adviceCount}次）：

"${playerInput}"

当前状态：
- 回合：第${turnNumber}回合
- 剩余行动点：${actionPoints - 1}/5
- 血量：${character.health}
- 意志：${character.will}
- 力量：${character.strength}
- 敏捷：${character.agility}
- 命运：${character.fate}

请提供3个可行的行动建议，每个建议需要说明：
1. 行动内容
2. 预期行动类型（大/中/小行动）
3. 成功概率
4. 可能的结果

保持简洁，每个建议100字以内。`;

      setStoryContent(prev => prev + `【${character.name}】${playerInput}\n\n`);
      setPlayerInput('');
      await callClaudeAPI(advicePrompt);
      return;
    }

    // 正常行动
    const actionPrompt = `玩家行动：

"${playerInput}"

当前状态：
- 回合：第${turnNumber}回合
- 剩余行动点：${actionPoints}/5
- 血量：${character.health}
- 意志：${character.will}
- 力量：${character.strength}
- 敏捷：${character.agility}
- 命运：${character.fate}

请作为AI主持人：
1. **首先判断这个行动的类型**：根据行动的难度、对主线影响、需要的能力，判定为"大行动（5点）"、"中行动（2点）"或"小行动（1点）"
2. 在回复开头明确说明："【判定：XX行动，消耗X点行动点】"
3. 描述这个行动的结果和场景变化
4. 判断行动是否成功（结合角色属性和行动难度，可以使用骰子检定概念）
5. 描述其他NPC的反应
6. 推进故事情节
7. 如果行动对原历史产生重大改变，提示获得的奖励和debuff

保持${storyExpectations.thrilling > 60 ? '紧张刺激' : ''}${storyExpectations.brainy > 60 ? '烧脑悬疑' : ''}${storyExpectations.tearful > 60 ? '感人至深' : ''}的叙事风格。

用第一人称${character.name}的视角讲述，字数250字左右。不要给出行动选项。`;

    setStoryContent(prev => prev + `【${character.name}】${playerInput}\n\n`);
    setPlayerInput('');
    await callClaudeAPI(actionPrompt);
  };

  const endTurn = () => {
    setTurnNumber(turnNumber + 1);
    setActionPoints(5);
    setAdviceCount(0);
    setStoryContent(prev => prev + `\n━━━━━━━━━━━━━━━━━━━━━━\n第${turnNumber + 1}回合开始\n行动点数：5 | 建议次数：3\n━━━━━━━━━━━━━━━━━━━━━━\n\n`);
  };

  if (gameState === 'setup') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-red-900 via-amber-900 to-yellow-800 p-6">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-8">
            <h1 className="text-5xl font-bold text-yellow-300 mb-2 flex items-center justify-center gap-3">
              <Scroll className="w-12 h-12" />
              三国纪元
            </h1>
            <p className="text-yellow-100 text-lg">视觉小说解谜游戏 · 赤壁之战</p>
          </div>

          <div className="bg-black bg-opacity-40 rounded-lg p-6 mb-6 backdrop-blur">
            <h2 className="text-2xl font-bold text-yellow-300 mb-4">故事期待设定</h2>
            <div className="space-y-4">
              {[
                { key: 'thrilling', label: '惊险刺激', icon: Zap, color: 'red' },
                { key: 'brainy', label: '烧脑解谜', icon: Sparkles, color: 'purple' },
                { key: 'tearful', label: '催泪感人', icon: Heart, color: 'pink' }
              ].map(({ key, label, icon: Icon }) => (
                <div key={key}>
                  <div className="flex items-center justify-between mb-2">
                    <label className="text-yellow-100 flex items-center gap-2">
                      <Icon className="w-5 h-5" />
                      {label}
                    </label>
                    <span className="text-yellow-300 font-bold">{storyExpectations[key]}</span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="100"
                    value={storyExpectations[key]}
                    onChange={(e) => setStoryExpectations(prev => ({
                      ...prev,
                      [key]: parseInt(e.target.value)
                    }))}
                    className="w-full"
                  />
                </div>
              ))}
            </div>
          </div>

          <div className="bg-black bg-opacity-40 rounded-lg p-6 backdrop-blur">
            <h2 className="text-2xl font-bold text-yellow-300 mb-4">选择你的角色</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {availableCharacters.map(char => (
                <div
                  key={char.id}
                  onClick={() => startGame(char)}
                  className="bg-gradient-to-br from-yellow-800 to-red-800 p-6 rounded-lg cursor-pointer hover:scale-105 transition-transform border-2 border-yellow-600 hover:border-yellow-400"
                >
                  <h3 className="text-2xl font-bold text-yellow-100 mb-1">{char.name}</h3>
                  <p className="text-yellow-300 text-sm mb-4">{char.title}</p>
                  
                  <div className="space-y-2 text-sm text-yellow-100">
                    <div className="flex justify-between">
                      <span>血量</span>
                      <span className="text-red-300">{char.health}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>意志</span>
                      <span className="text-blue-300">{char.will}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>力量</span>
                      <span className="text-orange-300">{char.strength}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>敏捷</span>
                      <span className="text-green-300">{char.agility}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>命运</span>
                      <span className="text-purple-300">{char.fate}</span>
                    </div>
                  </div>

                  <div className="mt-4 pt-4 border-t border-yellow-600">
                    <p className="text-xs text-yellow-200">
                      <strong>特性：</strong>{char.traits.join('、')}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-red-900 via-amber-900 to-yellow-800 p-4">
      <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-4 gap-4" style={{ height: 'calc(100vh - 2rem)' }}>
        
        {/* 左侧：角色状态面板 */}
        <div className="lg:col-span-1 bg-black bg-opacity-50 rounded-lg p-4 backdrop-blur overflow-y-auto">
          <div className="text-center mb-4">
            <h2 className="text-2xl font-bold text-yellow-300">{character.name}</h2>
            <p className="text-yellow-100 text-sm">{character.title}</p>
          </div>

          <div className="space-y-3 mb-4">
            <div className="bg-red-900 bg-opacity-50 p-3 rounded">
              <div className="flex items-center justify-between mb-1">
                <span className="text-yellow-100 text-sm flex items-center gap-1">
                  <Heart className="w-4 h-4" /> 血量
                </span>
                <span className="text-red-300 font-bold">{character.health}</span>
              </div>
              <div className="bg-black bg-opacity-50 h-2 rounded">
                <div className="bg-red-500 h-2 rounded" style={{ width: `${character.health}%` }}></div>
              </div>
            </div>

            <div className="bg-blue-900 bg-opacity-50 p-3 rounded">
              <div className="flex items-center justify-between mb-1">
                <span className="text-yellow-100 text-sm flex items-center gap-1">
                  <Sparkles className="w-4 h-4" /> 意志
                </span>
                <span className="text-blue-300 font-bold">{character.will}</span>
              </div>
              <div className="bg-black bg-opacity-50 h-2 rounded">
                <div className="bg-blue-500 h-2 rounded" style={{ width: `${character.will}%` }}></div>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-2 text-sm">
              <div className="bg-black bg-opacity-30 p-2 rounded">
                <div className="flex items-center gap-1 text-yellow-100">
                  <Sword className="w-4 h-4" /> 力量
                </div>
                <div className="text-orange-300 font-bold">{character.strength}</div>
              </div>
              <div className="bg-black bg-opacity-30 p-2 rounded">
                <div className="flex items-center gap-1 text-yellow-100">
                  <Wind className="w-4 h-4" /> 敏捷
                </div>
                <div className="text-green-300 font-bold">{character.agility}</div>
              </div>
              <div className="bg-black bg-opacity-30 p-2 rounded col-span-2">
                <div className="flex items-center gap-1 text-yellow-100">
                  <Star className="w-4 h-4" /> 命运
                </div>
                <div className="text-purple-300 font-bold">{character.fate}</div>
              </div>
            </div>
          </div>

          <div className="border-t border-yellow-600 pt-4 mb-4">
            <h3 className="text-yellow-300 font-bold mb-2 text-sm">任务</h3>
            <div className="space-y-2 text-xs">
              <div className="bg-yellow-900 bg-opacity-30 p-2 rounded">
                <div className="text-yellow-200 font-semibold mb-1">主线</div>
                <div className="text-yellow-100">{character.mainQuest}</div>
              </div>
              <div className="bg-blue-900 bg-opacity-30 p-2 rounded">
                <div className="text-blue-200 font-semibold mb-1">支线</div>
                <div className="text-blue-100">{character.sideQuest}</div>
              </div>
            </div>
          </div>

          <div className="border-t border-yellow-600 pt-4">
            <div className="flex justify-between items-center mb-2">
              <h3 className="text-yellow-300 font-bold text-sm">回合状态</h3>
              <button
                onClick={endTurn}
                className="bg-yellow-600 hover:bg-yellow-500 text-black px-3 py-1 rounded text-xs font-bold"
              >
                结束回合
              </button>
            </div>
            <div className="bg-black bg-opacity-30 p-3 rounded space-y-2">
              <div className="text-yellow-100 text-sm">第 {turnNumber} 回合</div>
              <div className="flex items-center justify-between">
                <span className="text-yellow-200 text-xs">行动点</span>
                <span className="text-yellow-300 font-bold text-lg">{actionPoints} / 5</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-blue-200 text-xs flex items-center gap-1">
                  <HelpCircle className="w-3 h-3" /> 建议次数
                </span>
                <span className="text-blue-300 font-bold">{3 - adviceCount} / 3</span>
              </div>
            </div>
          </div>

          <div className="mt-4 bg-amber-900 bg-opacity-30 p-3 rounded">
            <h4 className="text-yellow-300 font-semibold mb-2 text-xs">特性</h4>
            <div className="flex flex-wrap gap-1">
              {character.traits.map((trait, idx) => (
                <span
                  key={idx}
                  className="bg-yellow-600 text-black px-2 py-1 rounded text-xs font-semibold"
                >
                  {trait}
                </span>
              ))}
            </div>
          </div>
        </div>

        {/* 中间：故事文本区域 */}
        <div className="lg:col-span-2 bg-black bg-opacity-50 rounded-lg p-6 backdrop-blur flex flex-col">
          <div className="flex items-center justify-between mb-4 pb-3 border-b border-yellow-600">
            <h2 className="text-yellow-300 font-bold text-lg flex items-center gap-2">
              <Scroll className="w-5 h-5" />
              故事卷轴
            </h2>
            <span className="text-yellow-100 text-sm">滚轮阅读</span>
          </div>

          {/* 固定区域的故事文本 */}
          <div 
            ref={storyRef}
            className="flex-1 overflow-y-auto bg-amber-950 bg-opacity-30 rounded-lg p-4 mb-4"
            style={{ 
              scrollBehavior: 'smooth',
              minHeight: '400px'
            }}
          >
            <div className="text-yellow-50 whitespace-pre-wrap leading-relaxed font-serif">
              {storyContent}
              {isLoading && (
                <div className="flex items-center gap-2 text-yellow-300 animate-pulse mt-4">
                  <Scroll className="w-4 h-4" />
                  <span className="italic">AI主持人正在思考...</span>
                </div>
              )}
            </div>
          </div>

          {/* 输入区域 */}
          <div className="border-t border-yellow-600 pt-4">
            <div className="flex gap-2">
              <input
                value={playerInput}
                onChange={(e) => setPlayerInput(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && !isLoading && handlePlayerAction()}
                placeholder="输入你的行动或想法（输入'建议'可获得提示）..."
                className="flex-1 bg-black bg-opacity-50 text-yellow-100 px-4 py-3 rounded-lg border border-yellow-600 focus:border-yellow-400 outline-none"
                disabled={isLoading}
              />
              <button
                onClick={handlePlayerAction}
                disabled={isLoading || !playerInput.trim()}
                className="bg-yellow-600 hover:bg-yellow-500 disabled:bg-gray-600 text-black px-6 py-3 rounded-lg font-bold transition-colors"
              >
                行动
              </button>
            </div>
            <div className="mt-2 text-xs text-yellow-200">
              提示：AI主持人会根据你的行动自动判定为大/中/小行动并扣除相应点数
            </div>
          </div>
        </div>

        {/* 右侧：游戏规则面板 */}
        <div className="lg:col-span-1 bg-black bg-opacity-50 rounded-lg p-4 backdrop-blur overflow-y-auto">
          <h3 className="text-yellow-300 font-bold mb-4 text-lg">游戏规则</h3>
          
          <div className="space-y-4 text-sm text-yellow-100">
            <div className="bg-amber-900 bg-opacity-30 p-3 rounded">
              <h4 className="text-yellow-300 font-semibold mb-2">行动系统</h4>
              <ul className="space-y-1 text-xs">
                <li>• 每回合 5 个行动点</li>
                <li>• AI根据难度判定行动类型：</li>
                <li className="ml-3">- 大行动：5点</li>
                <li className="ml-3">- 中行动：2点</li>
                <li className="ml-3">- 小行动：1点</li>
                <li>• 玩家无法选择类型</li>
              </ul>
            </div>

            <div className="bg-blue-900 bg-opacity-30 p-3 rounded">
              <h4 className="text-blue-300 font-semibold mb-2">建议系统</h4>
              <ul className="space-y-1 text-xs">
                <li>• 每回合可请求3次建议</li>
                <li>• 每次建议消耗1点行动点</li>
                <li>• 输入包含"建议"、"帮助"等关键词即可</li>
                <li>• AI会提供3个可行方案</li>
              </ul>
            </div>

            <div className="bg-amber-900 bg-opacity-30 p-3 rounded">
              <h4 className="text-yellow-300 font-semibold mb-2">判定依据</h4>
              <div className="space-y-1 text-xs">
                <li>• 玩家六维能力</li>
                <li>• 对象能力强度</li>
                <li>• 现实难度</li>
                <li>• 对主线影响</li>
              </div>
            </div>

            <div className="bg-red-900 bg-opacity-30 p-3 rounded">
              <h4 className="text-red-300 font-semibold mb-2">⚠️ 核心规则</h4>
              <ul className="space-y-1 text-xs">
                <li>• 单次死亡即永久失去角色</li>
                <li>• 改变历史获得奖励但承受debuff</li>
                <li>• AI主持人动态调整剧情</li>
                <li>• 自由行动，无预设选项</li>
              </ul>
            </div>

            <div className="bg-purple-900 bg-opacity-30 p-3 rounded">
              <h4 className="text-purple-300 font-semibold mb-2">故事期待</h4>
              <div className="space-y-1 text-xs">
                <div className="flex justify-between">
                  <span>惊险</span>
                  <span className="text-red-300">{storyExpectations.thrilling}</span>
                </div>
                <div className="flex justify-between">
                  <span>烧脑</span>
                  <span className="text-purple-300">{storyExpectations.brainy}</span>
                </div>
                <div className="flex justify-between">
                  <span>催泪</span>
                  <span className="text-pink-300">{storyExpectations.tearful}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ThreeKingdomsGame;
